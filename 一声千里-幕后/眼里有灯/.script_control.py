from pathlib import Path
p=Path("\u540c\u5e27\u5bf9\u7167.html");s=p.read_text()
assert "aria-label=\"\u4e0a\u8272\u524d\u540e\u5bf9\u7167\"" in s, "aria-label=\"\u4e0a\u8272\u524d\u540e\u5bf9\u7167\""
s=s.replace("aria-label=\"\u4e0a\u8272\u524d\u540e\u5bf9\u7167\"","aria-label=\"\u540c\u4e00\u955c\u5934\u4fee\u524d\u4e0e\u4fee\u540e\"")
assert "split(i?.50:.315)" in s, "split(i?.50:.315)"
s=s.replace("split(i?.50:.315)","split(.5)")
assert "<strong>H</strong> \u5f55\u5c4f" in s, "<strong>H</strong> \u5f55\u5c4f"
s=s.replace("<strong>H</strong> \u5f55\u5c4f","<strong>H</strong> \u9690\u53bb\u9762\u677f")
assert "<div id=\"load\" role=\"status\">\u6b63\u5728\u5b9a\u4f4d\u540c\u4e00\u5e27\u2026</div>" in s, "<div id=\"load\" role=\"status\">\u6b63\u5728\u5b9a\u4f4d\u540c\u4e00\u5e27\u2026</"
s=s.replace("<div id=\"load\" role=\"status\">\u6b63\u5728\u5b9a\u4f4d\u540c\u4e00\u5e27\u2026</div>","<div id=\"load\" role=\"status\">\u6b63\u5728\u5b9a\u4f4d\u540c\u4e00\u5e27\u2026</div>")
p.write_text(s)
