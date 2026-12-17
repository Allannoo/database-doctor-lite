"""Local MCP stdio. No arbitrary SQL, connection profiles, writes or sampling."""
import json
import re
from pathlib import Path, PureWindowsPath
import sys
import subprocess
import threading

from doctor import VERSION, read_sql, reparse
from rules import RULES, SKIPS, analyze_sources

LEGACY = ("2025-11-25","2025-06-18","2025-03-26")
MODERN = "2026-07-28"
META = "io.modelcontextprotocol/"
MAX_FRAME = 16384
TOOL_TIMEOUT = 8
SERVER = {"name":"database-doctor-lite","version":VERSION}
MAX_INPUT = 8 * 1024 * 1024
# SQL explanations come from the same bilingual registry as the CLI.
RULE_TEXT = {
    key: (" ".join(english), " ".join(russian))
    for key, (_, russian, english) in RULES.items()
}
KINDS = ("sql",)
TOOLS = [
    {"name":"doctor_analyze",
     "description":("Analyze one local PostgreSQL .sql or .ddl file using a relative path under the permitted root. "
                    "Incomplete results do not imply a clean schema."),
     "annotations":{"readOnlyHint":True,"destructiveHint":False,"idempotentHint":True,"openWorldHint":False},
     "inputSchema":{"type":"object","properties":{
                   "path":{"type":"string","minLength":1,"maxLength":512},
                   "kind":{"type":"string","enum":list(KINDS)},"lang":{"type":"string","enum":["ru","en"]}},
                   "required":["path"],"additionalProperties":False}},
    {"name":"doctor_explain","description":"Explain a diagnostic rule without reading files.",
     "annotations":{"readOnlyHint":True,"destructiveHint":False,"idempotentHint":True,"openWorldHint":False},
     "inputSchema":{"type":"object","properties":{"rule":{"type":"string","maxLength":24},
                   "lang":{"type":"string","enum":["ru","en"]}},
                   "required":["rule"],"additionalProperties":False}},
]


def tool_result(value, failed=False):
    return {"content":[{"type":"text","text":json.dumps(value,ensure_ascii=False,separators=(",",":"))}],
            "isError":failed}


def local_path(root, supplied):
    if not isinstance(supplied,str) or not 1<=len(supplied)<=512 or not supplied.isprintable():
        raise ValueError()
    pieces = supplied.replace("\\","/").split("/")
    wp = PureWindowsPath(supplied)
    if wp.anchor or any(p in {"",".",".."} or p.endswith((" ",".")) or ":" in p or p.startswith(".") for p in pieces):
        raise ValueError()
    here = root
    for part in pieces:
        here /= part
        if reparse(here):
            raise ValueError()
    path = here.resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError()
    return path


def compact(r):
    # Project onto fixed labels only. No raw evidence, filenames or object names.
    entries = []
    for finding in r.get("findings",[])[:40]:
        rule = finding.get("rule","")
        if rule not in RULE_TEXT:
            continue
        item = {"rule":rule}
        severity = finding.get("severity")
        if severity in ("alert","error","warning","review","info","note","critical"):
            item["severity"] = severity
        line = finding.get("line")
        if type(line) is int and 0<line<=10**7:
            item["line"] = line
        item["source"] = "ddl"
        entries.append(item)
    result = {"status":"incomplete" if r.get("status")=="incomplete" or r.get("skipped") else "complete",
              "summary":{k:v for k,v in r.get("summary",{}).items() if k in {"warnings","findings","tables","foreign_keys"} and type(v) is int},
              "findings":entries,"omitted":len(r.get("findings",[]))-len(entries)}
    if result["status"]=="incomplete":
        reasons = []
        for gap in r.get("skipped",[]):
            code = gap.get("code")
            if code in SKIPS and code not in reasons:
                reasons.append(code)
        result["reasons"] = [{"code":code,"message":SKIPS[code][r.get("language")=="en"]}
                             for code in (reasons or ["bad_source"])[:6]]
    return result


def tool_call(root, params):
    tool, args = params.get("name"),params.get("arguments",{})
    if not isinstance(args,dict) or args.get("lang","en") not in ("ru","en"):
        return tool_result({"error":"invalid_arguments"},True)
    lang = args.get("lang","en")
    if tool=="doctor_explain" and set(args)<={"rule","lang"} and isinstance(args.get("rule"),str):
        rule = args["rule"]
        note = RULE_TEXT.get(rule)
        if not note:
            return tool_result({"error":"unknown_rule"},True)
        return tool_result({"rule":rule,"explanation":note[lang=="ru"]})
    if tool!="doctor_analyze" or set(args)-{"path","kind","lang"} or args.get("kind","sql") != "sql":
        return tool_result({"error":"invalid_arguments_or_tool"},True)
    try:
        path = local_path(root,args.get("path"))
        source = {"kind":"sql","name":"input.sql","text":read_sql(path,MAX_INPUT)}
        return tool_result(compact(analyze_sources([source],lang)))
    except (OSError,ValueError,TypeError,OverflowError,RuntimeError):
        return tool_result({"error":"input_not_available_or_not_supported"},True)


class RpcError(ValueError):
    def __init__(self, code, message, data=None):
        super().__init__(message)
        self.code = code
        self.data = data

    def as_response(self, ident):
        error = {"code":self.code, "message":str(self)}
        if self.data is not None:
            error["data"] = self.data
        return {"jsonrpc":"2.0", "id":ident if type(ident) in (str,int) else None, "error":error}


def response(root, request, initialized, call=tool_call):
    if not isinstance(request,dict) or request.get("jsonrpc")!="2.0" or not isinstance(request.get("method"),str):
        raise RpcError(-32600,"Invalid request")
    method = request["method"]
    request_id = request.get("id")
    if "id" in request and type(request_id) not in (str,int):
        raise RpcError(-32600,"Invalid request id")
    params = request.get("params",{})
    if not isinstance(params,dict):
        raise RpcError(-32602,"Invalid params")
    meta = params.get("_meta",{})
    if not isinstance(meta,dict):
        raise RpcError(-32602,"Invalid metadata")
    if "id" not in request:
        return None, (initialized or method=="notifications/initialized")
    version = meta.get(META+"protocolVersion")
    if version is not None and version != MODERN and method != "initialize":
        if not isinstance(version, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", version):
            raise RpcError(-32602, "Invalid protocol version")
        raise RpcError(-32022, "Unsupported protocol version",
                       {"requested":version, "supported":[MODERN, *LEGACY]})
    modern = version==MODERN or method=="server/discover"
    if method=="initialize":
        proposed = params.get("protocolVersion")
        value = {"protocolVersion":proposed if proposed in LEGACY else LEGACY[0],
                 "capabilities":{"tools":{}},"serverInfo":SERVER}
    elif method=="server/discover":
        value = {"supportedVersions":[MODERN], "capabilities":{"tools":{}}, "ttlMs":0, "cacheScope":"private"}
    elif method=="ping":
        value = {}
    elif not initialized and not modern:
        raise RpcError(-32002,"Initialize before listing or invoking tools")
    elif method=="tools/list":
        value = {"tools":TOOLS}
        if modern:
            value.update(ttlMs=0,cacheScope="private")
    elif method=="tools/call":
        value = call(root,params)
    else:
        raise RpcError(-32601,"Method not found")
    if modern:
        value["_meta"] = {META+"serverInfo":SERVER}
        value["resultType"] = "complete"
    return {"jsonrpc":"2.0","id":request_id,"result":value},initialized


def serve(root, pipe_in=None, pipe_out=None):
    try:
        if str(root).startswith(("\\\\","//")) or not root.is_dir() or reparse(root) or str(root.resolve()).startswith("\\\\"):
            raise ValueError()
        root = root.resolve(strict=True)
    except (OSError,ValueError,RuntimeError):
        print("MCP root is not a permitted local directory.",file=sys.stderr)
        return 2
    stream = pipe_in if pipe_in is not None else sys.stdin.buffer
    output = pipe_out if pipe_out is not None else sys.stdout.buffer
    initialized = False
    active = {}
    jobs = []
    state = threading.Lock()
    output_lock = threading.Lock()

    def send(result):
        if result is None:
            return
        try:
            frame=(json.dumps(result,ensure_ascii=True,separators=(",",":"))+"\n").encode("utf-8")
            with output_lock:
                output.write(frame)
                output.flush()
        except (BrokenPipeError,OSError):
            pass

    def execute(request, ident, slot):
        def isolate(root, params):
            payload = json.dumps(params,ensure_ascii=True).encode("utf-8")
            if len(payload)>MAX_FRAME:
                return tool_result({"error":"input_not_available_or_not_supported"},True)
            with state:
                if slot["cancelled"]:
                    return tool_result({"error":"cancelled"},True)
                try:
                    child = subprocess.Popen(
                        [sys.executable,"-B","-E","-s",str(Path(__file__).resolve()),"--worker",str(root)],
                        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                        creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
                except OSError:
                    return tool_result({"error":"analysis_worker_unavailable"},True)
                slot["process"] = child
            try:
                raw,_ = child.communicate(payload,timeout=TOOL_TIMEOUT)
                if child.returncode!=0 or len(raw)>MAX_FRAME:
                    return tool_result({"error":"analysis_worker_unavailable"},True)
                return json.loads(raw)
            except subprocess.TimeoutExpired:
                child.kill()
                child.communicate()
                return tool_result({"error":"analysis_timeout"},True)
            except (OSError,ValueError):
                return tool_result({"error":"analysis_worker_unavailable"},True)

        try:
            result,_=response(root,request,slot["initialized"],isolate)
        except RpcError as exc:
            result=exc.as_response(ident)
        with state:
            cancelled=slot["cancelled"]
        if not cancelled:
            send(result)
        with state:
            active.pop(ident,None)

    while line := stream.readline(MAX_FRAME+1):
        request = None
        try:
            if len(line)>MAX_FRAME:
                while line and not line.endswith(b"\n"):
                    line = stream.readline(MAX_FRAME+1)
                raise RpcError(-32600,"Message too large")
            request = json.loads(line.decode("utf-8"))
            if isinstance(request,dict) and request.get("jsonrpc")=="2.0":
                method=request.get("method")
                if method=="notifications/cancelled" and "id" not in request:
                    params=request.get("params")
                    ident=params.get("requestId") if isinstance(params,dict) else None
                    if type(ident) in (str,int):
                        with state:
                            slot=active.get(ident)
                            if slot:
                                slot["cancelled"]=True
                                child=slot["process"]
                                if child is not None and child.poll() is None:
                                    child.kill()
                    continue
                ident=request.get("id")
                if method=="tools/call" and type(ident) in (str,int):
                    with state:
                        if ident in active:
                            raise RpcError(-32600,"ID already active")
                        if len(active)>=2:
                            raise RpcError(-32001,"Too many active requests")
                        slot={"cancelled":False,"process":None,"initialized":initialized}
                        active[ident]=slot
                    jobs=[t for t in jobs if t.is_alive()]
                    work=threading.Thread(target=execute,args=(request,ident,slot),daemon=True)
                    jobs.append(work)
                    work.start()
                    continue
            result, initialized = response(root,request,initialized)
        except RpcError as exc:
            ident = request.get("id") if isinstance(request,dict) else None
            result = exc.as_response(ident)
        except (ValueError,RecursionError):
            result = {"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"Parse error"}}
        send(result)
    for job in jobs:
        job.join(TOOL_TIMEOUT+2)
    return 0


if __name__=="__main__":
    if len(sys.argv)!=3 or sys.argv[1]!="--worker":
        sys.exit(2)
    try:
        data=sys.stdin.buffer.read(MAX_FRAME+1)
        if len(data)>MAX_FRAME:
            sys.exit(2)
        params=json.loads(data)
        value=tool_call(Path(sys.argv[2]).resolve(strict=True),params)
        sys.stdout.buffer.write(json.dumps(value,ensure_ascii=True).encode("utf-8"))
    except (OSError,ValueError,TypeError):
        sys.exit(2)
