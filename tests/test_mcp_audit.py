"""MCP regression tests using only synthetic inputs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0,str(ROOT))

import doctor_mcp as mcp
from rules import RULES


class McpAuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="doctor-mcp-audit-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.schema = self.root / "private_marker.sql"
        self.schema.write_text("CREATE TABLE private_marker (id integer PRIMARY KEY);\n",encoding="utf-8")

    def call(self, name="doctor_analyze", *, failed=False, **args):
        reply = mcp.tool_call(self.root, {"name":name, "arguments":args})
        self.assertNotIn("private_marker",repr(reply))
        self.assertIs(reply["isError"],failed,reply)
        return json.loads(reply["content"][0]["text"])

    def test_every_ddl_rule_explained(self):
        self.schema.write_text(
            "CREATE TABLE private_marker(id int PRIMARY KEY);\n"
            "CREATE FUNCTION f() RETURNS int LANGUAGE sql SECURITY DEFINER AS $$ SELECT 1; $$;\n"
            "SET password_encryption='md5';",encoding="utf-8")
        data = self.call(path=self.schema.name)
        self.assertEqual({f["rule"] for f in data["findings"]},{"AC004","AC005"})
        for rule in RULES:
            with self.subTest(rule=rule):
                en = self.call("doctor_explain",rule=rule,lang="en")
                ru = self.call("doctor_explain",rule=rule,lang="ru")
                self.assertIn(RULES[rule][2][0],en["explanation"])
                self.assertIn(RULES[rule][1][0],ru["explanation"])

    def test_incomplete_reason_is_static_and_localized(self):
        self.schema.write_text("CREATE TABLE private_marker (id integer;",encoding="utf-8")
        en = self.call(path=self.schema.name)
        ru = self.call(path=self.schema.name,lang="ru")
        self.assertEqual(en["status"],"incomplete")
        self.assertEqual(en["reasons"][0]["code"],ru["reasons"][0]["code"])
        self.assertNotEqual(en["reasons"][0]["message"],ru["reasons"][0]["message"])
        result = mcp.compact({"status":"incomplete","findings":[{"rule":"private_marker"}],
                             "skipped":[{"code":"private_marker","message":"private_marker"}]})
        self.assertNotIn("private_marker",repr(result))

    def test_bounded_summary(self):
        self.schema.write_text("".join(f"CREATE TABLE private_marker{i}(id int);\n" for i in range(52)),
                               encoding="utf-8")
        result = self.call(path=self.schema.name)
        self.assertEqual((len(result["findings"]),result["omitted"]),(40,12))
        self.assertEqual(result["summary"]["warnings"],52)

    def test_hidden_redirect_and_oversized_inputs(self):
        for path in ("../private_marker.sql","C:/private_marker.sql","//host/share/private_marker.sql",
                     ".hidden/private_marker.sql","private_marker.sql:stream","private_marker.sql.",
                     "./private_marker.sql","private_marker.sql\u202e"):
            with self.subTest(path=path):
                self.call(path=path,failed=True)
        with patch.object(mcp, "reparse",return_value=True):
            self.call(path=self.schema.name,failed=True)
        with self.schema.open("wb") as stream:
            stream.truncate(mcp.MAX_INPUT+1)
        self.call(path=self.schema.name,failed=True)

    def exchange(self, packets, prefix=b""):
        data = prefix + b"".join(json.dumps(msg).encode()+b"\n" for msg in packets)
        p = subprocess.run([sys.executable,"-B",str(ROOT/"doctor.py"),"--mcp","--root",str(self.root)],
                           capture_output=True,input=data,cwd=self.root,timeout=18)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertNotIn(b"private_marker",p.stdout+p.stderr)
        return [json.loads(line) for line in p.stdout.splitlines()]

    def test_legacy_and_modern_stdio(self):
        for version in (*mcp.LEGACY,mcp.MODERN):
            with self.subTest(version=version):
                modern = version==mcp.MODERN
                meta = {"_meta":{mcp.META+"protocolVersion":version,
                                 mcp.META+"clientInfo":{"name":"doctor-test","version":"1"},
                                 mcp.META+"clientCapabilities":{}}} if modern else {}
                packets = [{"jsonrpc":"2.0","id":1,"method":"server/discover" if modern else "initialize",
                            "params":meta if modern else {"protocolVersion":version,"capabilities":{},
                                                           "clientInfo":{"name":"doctor-test","version":"1"}}}]
                if not modern:
                    packets.append({"jsonrpc":"2.0","method":"notifications/initialized"})
                packets += [
                    {"jsonrpc":"2.0","id":2,"method":"tools/list","params":meta},
                    {"jsonrpc":"2.0","id":3,"method":"tools/call",
                     "params":{**meta,"name":"doctor_analyze","arguments":{"path":self.schema.name}}}]
                greeting, listing, result = self.exchange(packets)
                if modern:
                    self.assertIn(version,greeting["result"]["supportedVersions"])
                else:
                    self.assertEqual(greeting["result"]["protocolVersion"],version)
                self.assertEqual([x["name"] for x in listing["result"]["tools"]],["doctor_analyze","doctor_explain"])
                self.assertFalse(result["result"]["isError"])
                self.assertEqual(json.loads(result["result"]["content"][0]["text"])["status"],"complete")

    def test_malformed_frames_and_protocol_version_leave_server_available(self):
        bad_version = {"_meta":{mcp.META+"protocolVersion":"2099-01-01"}}
        bad, oversized, version, ping = self.exchange([
            {"jsonrpc":"2.0","id":2,"method":"tools/list","params":bad_version},
            {"jsonrpc":"2.0","id":3,"method":"ping"}],
            b"{\n"+b"!"*(mcp.MAX_FRAME+1)+b"\n")
        self.assertEqual(bad["error"]["code"],-32700)
        self.assertEqual(oversized["error"]["code"],-32600)
        self.assertEqual(version["error"]["code"],-32022)
        self.assertIn(mcp.MODERN,version["error"]["data"]["supported"])
        self.assertEqual(ping["result"],{})

    def test_free_only_declares_and_reads_sql(self):
        props=mcp.TOOLS[0]["inputSchema"]["properties"]
        self.assertEqual(set(props),{"path","kind","lang"})
        self.assertEqual(props["kind"]["enum"],["sql"])
        self.assertEqual(set(mcp.RULE_TEXT),set(RULES))
        with patch.object(mcp,"local_path") as path:
            self.call(path=self.schema.name,kind="other",failed=True)
            self.call(path=self.schema.name,extra="anything",failed=True)
            self.call("doctor_explain",rule="UNKNOWN",failed=True)
            self.call("execute_sql",sql="SELECT 1",failed=True)
            path.assert_not_called()
        p=subprocess.run([sys.executable,"-B",str(ROOT/"doctor.py"),str(self.schema)],
                         capture_output=True,timeout=8)
        self.assertEqual(json.loads(p.stdout)["version"],mcp.SERVER["version"])


if __name__=="__main__":
    unittest.main()
