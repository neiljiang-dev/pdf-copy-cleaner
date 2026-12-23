# Tiny builder for Apple Shortcuts workflow dictionaries.
import plistlib, uuid, base64, urllib.parse, hashlib
FFFC = "\ufffc"
def uid(name):  # stable UUIDs so that rebuilding gives the same file
    return str(uuid.UUID(hashlib.md5(name.encode()).hexdigest())).upper()
class Out:
    def __init__(s, u, name, agg=None): s.u, s.name, s.agg = u, name, agg or []
    def ref(s):
        d = {"Type": "ActionOutput", "OutputUUID": s.u, "OutputName": s.name}
        if s.agg: d["Aggrandizements"] = s.agg
        return d
    def as_text(s): return Out(s.u, s.name, [{"Type": "WFCoercionVariableAggrandizement", "CoercionItemClass": "WFStringContentItem"}])
    def as_rich(s): return Out(s.u, s.name, [{"Type": "WFCoercionVariableAggrandizement", "CoercionItemClass": "WFRichTextContentItem"}])
class Special:
    def __init__(s, t, agg=None): s.t, s.agg = t, agg
    def ref(s):
        d = {"Type": s.t}
        if s.agg: d["Aggrandizements"] = s.agg
        return d
INPUT, CLIP = Special("ExtensionInput"), Special("Clipboard")
class Var:
    def __init__(s, n): s.n = n
    def ref(s): return {"Type": "Variable", "VariableName": s.n}
def att(v): return {"Value": v.ref(), "WFSerializationType": "WFTextTokenAttachment"}
def txt(*parts):
    s, r = "", {}
    for p in parts:
        if isinstance(p, str): s += p
        else:
            n = len(s.encode("utf-16-le")) // 2
            r["{%d, 1}" % n] = p.ref(); s += FFFC
    if not r: return s
    return {"Value": {"string": s, "attachmentsByRange": r}, "WFSerializationType": "WFTextTokenString"}
class WF:
    def __init__(s, name): s.name, s.a, s.n = name, [], 0
    def add(s, ident, out=None, **params):
        s.n += 1
        params["UUID"] = uid("%s/%d/%s" % (s.name, s.n, out or ident))     # every action needs one: "Always Allow" is remembered per action
        if out: params.setdefault("CustomOutputName", out)
        s.a.append({"WFWorkflowActionIdentifier": "is.workflow.actions." + ident, "WFWorkflowActionParameters": params})
        return Out(params["UUID"], out) if out else None
    def doc(s, **over):
        d = {"WFWorkflowClientVersion": "5206.0.6.501", "WFWorkflowMinimumClientVersion": 900, "WFWorkflowMinimumClientVersionString": "900",
             "WFWorkflowIcon": {"WFWorkflowIconStartColor": 463140863, "WFWorkflowIconGlyphNumber": 59446},
             "WFWorkflowTypes": [], "WFQuickActionSurfaces": [], "WFWorkflowInputContentItemClasses": ["WFStringContentItem", "WFRichTextContentItem"],
             "WFWorkflowOutputContentItemClasses": [], "WFWorkflowHasOutputFallback": False, "WFWorkflowHasShortcutInputVariables": True,
             "WFWorkflowImportQuestions": [], "WFWorkflowActions": s.a}
        d.update(over); return d
    def save(s, path, **over):
        with open(path, "wb") as f: plistlib.dump(s.doc(**over), f, fmt=plistlib.FMT_BINARY)

# ---- control flow -------------------------------------------------------
HAS, HASNT, IS, ISNT, CONTAINS, NOTCONTAINS, BEGINS = 100, 101, 4, 5, 99, 999, 8
class If:
    """with If(w, var, HAS): ...   optional:  i.otherwise()"""
    def __init__(s, w, v, cond, value=None): s.w, s.v, s.c, s.val = w, v, cond, value
    def __enter__(s):
        s.w.n += 1; s.g = uid("%s/if/%d" % (s.w.name, s.w.n))
        p = {"UUID": uid("%s/if/%d/0" % (s.w.name, s.w.n)), "GroupingIdentifier": s.g, "WFControlFlowMode": 0, "WFCondition": s.c, "WFInput": {"Type": "Variable", "Variable": att(s.v)}}
        if s.val is not None: p["WFConditionalActionString"] = s.val
        s.w.a.append({"WFWorkflowActionIdentifier": "is.workflow.actions.conditional", "WFWorkflowActionParameters": p}); return s
    def _m(s, m):
        s.w.n += 1
        s.w.a.append({"WFWorkflowActionIdentifier": "is.workflow.actions.conditional", "WFWorkflowActionParameters": {"GroupingIdentifier": s.g, "WFControlFlowMode": m, "UUID": uid("%s/if/%d/%d" % (s.w.name, s.w.n, m))}})
    def otherwise(s): s._m(1)
    def __exit__(s, *a): s._m(2)
def coerce(v, cls):
    r = v.ref(); r = dict(r); r["Aggrandizements"] = [{"Type": "WFCoercionVariableAggrandizement", "CoercionItemClass": cls}]
    class C:
        def ref(self): return r
    return C()
def app_trigger(state, apps, name):
    return {"WFTriggerIdentifier": "WFAppInFocusTrigger", "WFTriggerUUID": uid(name + "/trigger"),
            "WFTriggerSerializedParameters": {"WFAppState": state, "WFSelectedApps": [{"BundleIdentifier": b, "Name": n, "TeamIdentifier": "0000000000"} for b, n in apps]}}
