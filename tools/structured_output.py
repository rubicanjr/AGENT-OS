#!/usr/bin/env python3
# structured_output.py - D-217 katmanli model cikti dogrulamasi. Yalniz stdlib.
import json, math, sys

MAX_DEPTH = 100  # ic ice siniri: platformdan bagimsiz, yigin derinligine degil acik olcuye bagli
ALLOWED = {"type", "required", "properties", "additionalProperties", "items", "enum"}
TRUNCATED = {"length", "max_tokens"}
REFUSED = {"refusal", "content_filter"}
COMPLETE = {"stop", "eos", "end_turn", "stop_sequence"}

def issue(loc, typ, msg):
    return {"loc": str(loc), "type": str(typ), "msg": str(msg)}

def _dup_free(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("JSON_DUPLICATE")
        out[k] = v
    return out

def _nonfinite(x): raise ValueError("JSON_NONFINITE")

def _finite_float(x):
    f = float(x)
    return f if math.isfinite(f) else _nonfinite(x)

def _json_depth(text):
    """string/escape duyarli en derin kume ic ice sayisi; RecursionError'a degil acik olcuye dayanir."""
    d, mx, ins, esc = 0, 0, False, False
    for ch in text:
        if esc: esc = False; continue
        if ins:
            if ch == "\\": esc = True
            elif ch == '"': ins = False
        elif ch == '"': ins = True
        elif ch in "[{":
            d += 1; mx = max(mx, d)
            if mx > MAX_DEPTH: return mx
        elif ch in "]}": d -= 1
    return mx

def parse_json_content(text):
    """(deger, issue|None); bos/bozuk icerik ayrilir, ham icerik saklanmaz."""
    if not isinstance(text, str) or not text.strip():
        return None, issue("$", "empty_content", "model yaniti bos")
    if _json_depth(text) > MAX_DEPTH:
        return None, issue("$", "json_depth", "ic ice derinlik siniri")
    try:
        return json.loads(text, object_pairs_hook=_dup_free, parse_constant=_nonfinite, parse_float=_finite_float), None
    except (ValueError, TypeError, RecursionError) as e:
        msg = "ic ice derinlik siniri" if isinstance(e, RecursionError) else (str(e).splitlines() or [""])[0]
        typ = "json_depth" if isinstance(e, RecursionError) else {"JSON_DUPLICATE": "json_duplicate", "JSON_NONFINITE": "json_nonfinite"}.get(msg, "json_syntax")
        return None, issue("$", typ, "JSON parse edilemedi" + (": " + msg if typ in ("json_syntax", "json_depth") else ""))

def _type_ok(value, typ):
    if typ == "object":
        return isinstance(value, dict)
    if typ == "array":
        return isinstance(value, list)
    if typ == "string":
        return isinstance(value, str)
    if typ == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if typ == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool) and (isinstance(value, int) or math.isfinite(value))
    if typ == "boolean":
        return isinstance(value, bool)
    if typ == "null":
        return value is None
    return False

def _unsupported(schema, path="$", depth=0):
    if depth > MAX_DEPTH:
        return [issue(path, "schema_depth", "sema ic ice derinlik siniri")]  # derin/dongulu sema: fail-closed, deterministik
    if not isinstance(schema, dict):
        return [issue(path, "schema_type", "schema obje degil")]
    bad = sorted(k for k in schema if k not in ALLOWED)
    out = [issue(path, "schema_unsupported", "desteklenmeyen schema anahtari: " + k) for k in bad]
    props = schema.get("properties")
    if props is not None and not isinstance(props, dict):
        out.append(issue(path + ".properties", "schema_type", "properties obje olmali"))
    elif isinstance(props, dict):
        for name, sub in props.items():
            out += _unsupported(sub, path + "." + str(name), depth + 1)
    req = schema.get("required")
    if req is not None and (not isinstance(req, list) or any(not isinstance(x, str) for x in req)):
        out.append(issue(path + ".required", "schema_type", "required string listesi olmali"))
    if "items" in schema and not isinstance(schema.get("items"), dict):
        out.append(issue(path + ".items", "schema_type", "items obje olmali"))
    elif isinstance(schema.get("items"), dict):
        out += _unsupported(schema["items"], path + "[]", depth + 1)
    if "enum" in schema and not isinstance(schema.get("enum"), list):
        out.append(issue(path + ".enum", "schema_type", "enum liste olmali"))
    if "additionalProperties" in schema and not isinstance(schema.get("additionalProperties"), bool):
        out.append(issue(path + ".additionalProperties", "schema_type", "additionalProperties bool olmali"))
    return out

def validate_schema(value, schema, path="$"):
    """Desteklenen JSON Schema alt kumesi; desteklenmeyen anahtar fail-closed."""
    bad = _unsupported(schema, path)
    if bad:
        return bad
    out = []
    typ = schema.get("type")
    if typ is not None:
        types = typ if isinstance(typ, list) else [typ]
        if not any(_type_ok(value, t) for t in types):
            return out + [issue(path, "type", "beklenen tip " + "/".join(map(str, types)))]
    if "enum" in schema and not any(v == value and isinstance(v, bool) == isinstance(value, bool) for v in schema["enum"]):
        out.append(issue(path, "enum", "deger izinli enum disinda"))
    if isinstance(value, dict):
        props = schema.get("properties") or {}
        for key in schema.get("required") or []:
            if key not in value:
                out.append(issue(path + "." + str(key), "required", "zorunlu alan yok"))
        for key, val in value.items():
            if key in props:
                out += validate_schema(val, props[key], path + "." + str(key))
            elif schema.get("additionalProperties") is False:
                out.append(issue(path, "additional", "tanimlanmamis alan"))
    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for i, item in enumerate(value):
            out += validate_schema(item, schema["items"], path + "[" + str(i) + "]")
    return out

def _issues(raw, loc="$", typ="business"):
    out = []
    for x in raw or []:
        out.append(x if isinstance(x, dict) and {"loc", "type", "msg"} <= set(x) else issue(loc, typ, x))
    return out

def validate_response(content, schema, finish_reason="stop", semantic=None, validators=()):
    """layer0 zarf -> layer1 JSON -> layer2 sema -> layer3 is -> layer4 istek."""
    def result(layer, action, value=None, issues=()):
        return {"ok": action == "proceed", "layer": layer, "action": action,
                "value": value, "issues": list(issues)}
    fr = str(finish_reason or "").strip().lower()
    if fr in REFUSED:
        return result(0, "reject", issues=[issue("$", "output_refused", "finish_reason=" + fr)])
    if fr not in COMPLETE:  # bilinmeyen/eksik zarf tamam sayilmaz (fail-closed)
        return result(0, "fallback", issues=[issue("$", "output_truncated", "finish_reason=" + fr) if fr in TRUNCATED else issue("$", "output_incomplete", "finish_reason bilinmiyor")])
    value, err = parse_json_content(content)
    if err:
        act = {"empty_content": "reject", "json_depth": "fallback"}.get(err["type"], "repair")
        return result(0 if err["type"] == "empty_content" else 1, act, issues=[err])
    if schema is None:
        return result(2, "reject", issues=[issue("$", "schema_missing", "schema verilmedi; dogrulama atlama yok")])
    try: problems = validate_schema(value, schema)
    except RecursionError: return result(2, "reject", issues=[issue("$", "schema_depth", "sema ic ice derinlik siniri")])  # derin sema: fail-closed
    if problems:
        action = "reject" if any(i["type"].startswith("schema_") for i in problems) else "repair"
        return result(2, action, value, problems)
    if semantic is not None:
        try:
            problems = _issues(semantic(value))
        except Exception as e:
            problems = [issue("$", "semantic_error", type(e).__name__)]
        if problems:
            return result(3, "repair", value, problems)
    for fn in validators or []:
        try:
            problems = _issues(fn(value), typ="request")
        except Exception as e:
            problems = [issue("$", "request_error", type(e).__name__)]
        if problems:
            return result(4, "repair", value, problems)
    return result(4, "proceed", value)

def error_message(issues):
    parts = []
    for i in issues or []:
        parts.append("[%s] %s: %s" % (i.get("loc", "$"), i.get("type", "unknown"), i.get("msg", "")))
    msg = "; ".join(parts) or "dogrulama hatasi yok"
    return msg[:500]

def repair_decision(result, attempt=1, max_attempts=2):
    if result.get("ok"):
        return "proceed"
    if result.get("action") in ("reject", "fallback"):
        return result.get("action")
    return "repair" if int(attempt) < int(max_attempts) else "fallback"

def self_test():
    schema = {"type":"object","required":["status","total"],"additionalProperties":False,
              "properties":{"status":{"enum":["ok","unreadable"]},"total":{"type":"number"},
                            "items":{"type":"array","items":{"type":"object","required":["name"],"properties":{"name":{"type":"string"}}}}}}
    ok=[]
    # R1 zarf kontrolleri
    r=validate_response("", schema); ok.append(("R1a bos icerik layer0", r["layer"]==0 and r["action"]=="reject" and not r["ok"]))
    r=validate_response("{}", schema, finish_reason="length"); ok.append(("R1b length layer0 fallback", r["layer"]==0 and r["action"]=="fallback"))
    r=validate_response("{}", schema, finish_reason="content_filter"); ok.append(("R1c ret layer0 reject", r["layer"]==0 and r["action"]=="reject"))
    # R2 sozdizimi ve sema
    r=validate_response("{", schema); ok.append(("R2a bozuk JSON layer1", r["layer"]==1 and r["issues"][0]["type"]=="json_syntax"))
    r=validate_response('{"status":"ok"}', schema); ok.append(("R2b eksik alan loc", r["layer"]==2 and any(i["loc"]=="$.total" and i["type"]=="required" for i in r["issues"])))
    r=validate_response('{"status":"bad","total":1}', schema); ok.append(("R2c enum hatasi", any(i["type"]=="enum" for i in r["issues"])))
    r=validate_response('{"status":"ok","total":"1"}', schema); ok.append(("R2d tip hatasi", any(i["loc"]=="$.total" and i["type"]=="type" for i in r["issues"])))
    r=validate_response('{"status":"ok","total":1,"x":0}', schema); ok.append(("R2e fazla alan", any(i["type"]=="additional" for i in r["issues"])))
    r=validate_response('{"status":"ok","total":1,"items":[{"name":"a"}]}', schema); ok.append(("R2f gecerli kayit", r["ok"] and r["layer"]==4))
    r=validate_response('{"status":"ok","total":1,"items":[{}]}', schema); ok.append(("R2g ic ice required loc", any(i["loc"]=="$.items[0].name" for i in r["issues"])))
    # R3 anlam ve istek kontrolu
    sem=lambda v: [] if v.get("total")==1 else [issue("$.total","business","total kalemlerle uyusmuyor")]
    r=validate_response('{"status":"ok","total":2}', schema, semantic=sem)
    ok.append(("R3a is kurali layer3", r["layer"]==3 and r["issues"][0]["loc"]=="$.total"))
    req=lambda v: [] if v.get("status")=="ok" else ["durum ok degil"]
    r=validate_response('{"status":"ok","total":1}', schema, validators=[req])
    ok.append(("R3b istek kontrolu layer4 pass", r["ok"] and r["layer"]==4))
    # R4 mesaj ve karar
    msg=error_message(r["issues"] or [issue("$.total","business","2 != 1")])
    ok.append(("R4a hata mesaji alan/tur/deger", "$.total" in msg and "business" in msg and "2 != 1" in msg and "http" not in msg))
    bad={"ok":False,"layer":2,"action":"repair","issues":[issue("$","type","x")]}
    ok.append(("R4b hak varken repair", repair_decision(bad,1,2)=="repair"))
    ok.append(("R4c hak dolunca fallback", repair_decision(bad,2,2)=="fallback"))
    ok.append(("R4d layer0 ret reject", repair_decision({"ok":False,"layer":0,"action":"reject"},1,2)=="reject"))
    # R5 sema desteklenmeyen anahtar fail-closed
    r=validate_response('{"status":"ok","total":1}', dict(schema, patternProperties={}))
    ok.append(("R5 unsupported schema fail-closed", not r["ok"] and r["issues"][0]["type"]=="schema_unsupported"))
    r=validate_response('{"status":"ok","total":1}', {"type":"object","properties":[]})
    ok.append(("R5b malformed schema cokmeden reject", not r["ok"] and r["action"]=="reject"))
    r=validate_response('{"status":"ok","total":NaN}', schema)
    ok.append(("R6a NaN JSON reddedilir", not r["ok"] and any(i["type"]=="json_nonfinite" for i in r["issues"])))
    r=validate_response('{"status":"ok","total":Infinity}', schema)
    ok.append(("R6b Infinity JSON reddedilir", not r["ok"] and any(i["type"]=="json_nonfinite" for i in r["issues"])))
    r=validate_response('{"status":"ok","total":1,"total":2}', schema)
    ok.append(("R6c yinelenen alan reddedilir", not r["ok"] and any(i["type"]=="json_duplicate" for i in r["issues"])))
    r=validate_response('{"status":"SENTINEL_ENUM","total":1}', schema)
    ok.append(("R6d enum ham degeri sizmaz", any(i["type"]=="enum" for i in r["issues"]) and "SENTINEL_ENUM" not in error_message(r["issues"])))
    ok.append(("R6e programatik nonfinite reddedilir", any(i["type"]=="type" for i in validate_schema(float("nan"), {"type":"number"}))))
    r1=validate_response('{"status":"ok","total":1,"SENTINEL_KEY":0}', schema); r2=validate_response('{"status":"ok","total":1,"SENTINEL_DUP":1,"SENTINEL_DUP":2}', schema)
    ok.append(("R6f model anahtar adi hata metnine sizmaz", r1["issues"][0]["type"]=="additional" and "SENTINEL" not in error_message(r1["issues"]+r2["issues"])))
    big=[validate_response(t, {}) for t in ('{"x":1e400}', '[-1e400]', '{"x":{"y":1E+999}}')]
    ok.append(("R6g tipsiz alanda tasan sayi reddedilir", all(r["issues"] and r["issues"][0]["type"]=="json_nonfinite" for r in big) and validate_response('{"x":1.5e300,"y":-0.0}', {})["ok"]))
    r=validate_response("["*3000+"]"*3000, {}); ok.append(("R7a derin ic ice JSON cokmeden fallback", r["action"]=="fallback" and r["issues"][0]["type"]=="json_depth"))
    ok.append(("R7b eksik/bilinmeyen finish_reason fallback", all(validate_response('{"x":1}', {}, finish_reason=f)["action"]=="fallback" for f in (None, "", "error")) and validate_response('{"x":1}', {}, finish_reason="end_turn")["ok"]))
    ok.append(("R7c istisna metni ham deger tasimaz", "SENTINEL_EXC" not in error_message(validate_response('{"x":1}', {}, semantic=lambda v: (_ for _ in ()).throw(ValueError("SENTINEL_EXC")))["issues"])))
    deep={}
    for _ in range(3000): deep={"type":"object","properties":{"a":deep}}
    ok.append(("R7d derin sema cokmeden reject", validate_response('{"a":1}', deep)["issues"][0]["type"]=="schema_depth"))
    ok.append(("R7e enum bool/int ayrimi", not validate_response("true", {"enum":[1]})["ok"] and validate_response("1", {"enum":[1]})["ok"]))
    cyc={"type":"object","properties":{}}; cyc["properties"]["loop"]=cyc
    ok.append(("R7f dongulu sema cokmeden reject", validate_response('{"a":1}', cyc)["action"]=="reject" and any(i["type"]=="schema_depth" for i in validate_response('{"a":1}', cyc)["issues"])))
    ok.append(("R7g schema None reject", validate_response('{"a":1}', None)["action"]=="reject" and validate_response('{"a":1}', None)["issues"][0]["type"]=="schema_missing"))
    for n,p in ok: print(("[OK]  " if p else "[FAIL] ")+n)
    return 0 if all(p for _,p in ok) and len(ok)==32 else 1

def main(argv):
    if "--self-test" in argv: return self_test()
    print("kullanim: python tools/structured_output.py --self-test")
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
