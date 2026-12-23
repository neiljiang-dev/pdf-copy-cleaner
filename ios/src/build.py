#!/usr/bin/env python3
# Builds the shortcut file from the text rules (improved from the Mac script) and engine.js.
#   python3 build.py <rules.js> <out.shortcut> [--compat] [--debug NAME] [--broken-engine]
import sys, re, urllib.parse, plistlib
from wf import *
args = sys.argv[1:]
rules_path, out_path = args[0], args[1]
compat = "--compat" in args                                                  # for iOS 26 and older: no trigger, no storage
debug = args[args.index("--debug") + 1] if "--debug" in args else None       # test build: other name and trigger app, "auto" may run on a Mac
dry = "--dry" in args                                                        # test build: writes down what it would copy and say, and does neither
broken = "--broken-engine" in args                                           # test build: pretend that JavaScript gives nothing
NAME = debug or ("整理PDF文字（旧系统）" if compat else "整理PDF文字")

# ---- the page that runs the rules ------------------------------------------
def squeeze(js):                                    # drop comment lines and indentation, nothing else
    return "\n".join(l.strip() for l in js.split("\n") if l.strip() and not l.strip().startswith("//"))
rules, engine = open(rules_path, encoding="utf-8").read(), open("engine.js", encoding="utf-8").read()
if debug: assert "/*MAC*/" in engine; engine = engine.replace("/*MAC*/", "false &&")
if broken: engine = engine.replace("document.body.textContent =", "window.x =")
page = '<!DOCTYPE html><html><head><meta charset="utf-8"></head><body></body><script>' + squeeze(rules) + "\n" + squeeze(engine) + "</script></html>"
assert "#" not in page, "a # breaks data: pages since iOS 17"
assert page.count("@@MODE@@") == 1 and page.count("@@TEXT@@") == 1 and page.index("@@MODE@@") < page.index("@@TEXT@@")
q = lambda s: urllib.parse.quote(s, safe="")
p1, rest = page.split("@@MODE@@"); p2, p3 = rest.split("@@TEXT@@")

# ---- the names Apple shows for kinds of content, in every system language ----
table = plistlib.load(open("/System/Library/PrivateFrameworks/ContentKit.framework/Resources/Localizable.loctable", "rb"))
def names(*keys):
    r = []
    for lang in ["en", "zh_CN", "zh_TW", "zh_HK"] + sorted(table):
        for k in keys:
            v = table[lang].get(k) if isinstance(table[lang], dict) else None
            if isinstance(v, str) and v not in r: r.append(v)
    return "|" + "|".join(r) + "|"
APP, TEXT = names("App"), names("Text (singular)", "Text (plural)", "Rich text (singular)", "Rich text (plural)")

w = WF(NAME)
def comment(t): w.add("comment", None, WFCommentActionText=t)
def const(name, *t): return w.add("gettext", name, WFTextActionText=txt(*t))
def setv(name, v): w.add("setvariable", None, WFVariableName=name, WFInput=att(v))
LOG = Var("日志")
def note(*p): setv("日志", const("日志", LOG, *p))
# Messages are only prepared here and shown at the very end, by one single action: iOS remembers "Always Allow" per action.
def say(title, body): setv("提示标题", const("提示标题", title)); setv("提示内容", const("提示内容", body))
def alert(title, body): setv("弹窗标题", const("弹窗标题", title)); setv("弹窗内容", const("弹窗内容", body))
def show():
    T, B, AT, AB = Var("提示标题"), Var("提示内容"), Var("弹窗标题"), Var("弹窗内容")
    with If(w, T, HAS):
        if dry: note("SAY ", T, " / ", B, "\n")
        else: w.add("notification", None, WFNotificationActionTitle=txt(T), WFNotificationActionBody=txt(B), WFNotificationActionSound=False)
    with If(w, AT, HAS):
        if dry: note("ALERT ", AT, " / ", AB, "\n")
        else: w.add("alert", None, WFAlertActionTitle=txt(AT), WFAlertActionMessage=txt(AB), WFAlertActionCancelButtonShown=False)
def replace(src, find, repl, name="文字"): return w.add("text.replace", name, WFInput=txt(src), WFReplaceTextFind=find, WFReplaceTextReplace=repl, WFReplaceTextRegularExpression=True, WFReplaceTextCaseSensitive=True)
def store(key, *v): w.add("setstoredcontent", None, WFStoredContentKey=key, WFInput=txt(*v))
def copy(v): note("COPY ", v, "\n") if dry else w.add("setclipboard", None, WFInput=att(v))
def stop():
    if not dry: return w.add("exit")
    note("END ", MODE); store("debug-log", LOG); w.add("output", None, WFOutput=txt(LOG))
MODE, RAW, TODO, SEEN, OUT, TIDY = Var("方式"), Var("原文"), Var("要整理"), Var("整理过了"), Var("整理好的文字"), Var("本来就整齐")

if compat:
    comment("整理PDF文字（iPhone / iPad 系统版本低于 27 时用这个）\n把从 PDF 拷贝来的文字接好：去掉多余的换行，保留段落、圆点和编号。\n用法：拷贝之后点一下；或者选中文字 › 共享… › 选它。")
else:
    comment("整理PDF文字\n把从 PDF 拷贝来的文字接好：去掉多余的换行，保留段落、圆点和编号。\n\n自动：离开 Preview（预览）时自动整理。上面的开关，每台设备要各打开一次。\n手动：拷贝之后点一下这个快捷指令。\n共享：选中文字 › 共享… › 整理PDF文字。")
if not compat: comment("自动整理以后，要不要弹出提示？不想看到，就把下面的“开”改成“关”。")
SHOW = const("自动提示", "开")

# ---- 1. how was it started, and with which text? ----------------------------
if dry:
    with If(w, INPUT, HAS):
        with If(w, w.add("detect.text", "测试命令", WFInput=att(INPUT)), IS, "@@READ"): w.add("output", None, WFOutput=txt(w.add("getstoredcontent", "记录", WFStoredContentKey="debug-log")))
TAP, AUTO, SHARE, TEST = (const("方式 " + m, m) for m in ("tap", "auto", "share", "test"))
setv("方式", TAP)
with If(w, INPUT, HAS):
    T = w.add("getitemtype", "输入类型", WFInput=att(INPUT))
    with If(w, const("“App”的各种叫法", APP), CONTAINS, txt("|", T, "|")) as i:
        setv("方式", AUTO)
        i.otherwise()
        setv("方式", SHARE); setv("原文", w.add("detect.text", "共享的文字", WFInput=att(INPUT)))
with If(w, MODE, ISNT, "share"):
    C = w.add("getclipboard", "剪贴板")
    with If(w, C, HAS):
        T = w.add("getitemtype", "剪贴板类型", WFInput=att(C))
        with If(w, const("“文本”的各种叫法", TEXT), CONTAINS, txt("|", T, "|")):      # leaves pictures and files alone
            setv("原文", w.add("detect.text", "剪贴板文字", WFInput=att(C)))

# ---- 2. is there anything to do? --------------------------------------------
def by_lines():
    with If(w, RAW, CONTAINS, "\n") as k:
        setv("要整理", MODE)
        k.otherwise()
        setv("只有一行", MODE)
with If(w, RAW, HAS):
    with If(w, MODE, IS, "share") as i:
        setv("要整理", MODE)
        i.otherwise()
        if compat: by_lines()
        else:                                         # skip text that this shortcut has already cleaned
            H = w.add("hash", "原文指纹", WFInput=att(RAW), WFHashType="MD5")
            L = w.add("getstoredcontent", "上次的指纹", WFStoredContentKey="last")
            with If(w, const("对比", "=", L), IS, txt("=", H)) as j:
                setv("整理过了", MODE)
                j.otherwise()
                by_lines()

# ---- 3. tapped with nothing to clean: test itself with a built-in sample ------
SAMPLE = "整理测试\n从 PDF 拷贝的文字，常常在句子中间断\n开。\n• 列表里的每一条，也会被拆成好\n几行。\n• The same hap-\npens in English."      # the plain fallback would glue the heading, so passing means the real rules ran
EXPECT = "整理测试\n从 PDF 拷贝的文字，常常在句子中间断开。\n• 列表里的每一条，也会被拆成好几行。\n• The same happens in English."
with If(w, TODO, HASNT):
    with If(w, MODE, IS, "auto"): stop()
    with If(w, SEEN, HAS) as i:
        say("已经整理好了 ✓", "直接粘贴就行。")
        i.otherwise()
        with If(w, Var("只有一行"), HAS) as j:
            say("不用整理 ✓", "这段文字只有一行，直接粘贴就行。")
            j.otherwise()
            setv("方式", TEST); setv("要整理", TEST); setv("原文", const("自检文字", SAMPLE))

with If(w, TODO, HAS):
    # ---- 4. run the rules inside an invisible blank page --------------------------
    B = w.add("base64encode", "编码", WFInput=att(RAW), WFEncodeMode="Encode", WFBase64LineBreakMode="None")
    U = w.add("url", "整理规则", WFURLActionURL=txt("data:text/html;charset=utf-8," + q(p1), MODE, q(p2), B, q(p3)))
    P = const("页面结果", coerce(U, "WFRichTextContentItem"))
    with If(w, P, CONTAINS, "%END") as i:
        setv("整理好的文字", w.add("urlencode", "解码", WFInput=txt(replace(P, r"\s+|%END[\s\S]*", "", "去掉结尾标记")), WFEncodeMode="Decode"))
        i.otherwise()
        with If(w, P, NOTCONTAINS, "%SAME"):              # the page gave nothing at all: plain search and replace instead,
            with If(w, MODE, ISNT, "auto"):               # but never automatically, because its safety checks live in the page
                X = replace(RAW, r"[ \t]*(?:\r\n?|[\n\u2028\u2029])", "\n")
                X = replace(X, r"\n[ \t]*\n\s*", "\ue000\ue000")
                X = replace(X, r"\n(?=[ \t]*(?:[\u2022\u2023\u2043\u2219\u25A0\u25A1\u25AA\u25AB\u25B6\u25B8\u25BA\u25C6\u25C7\u25CB\u25CF\u25E6\u2713\u2714\u27A2\u27A4\uF000-\uF0FF]|[-*\u00B7\u2013\u2014][ \t]|[(\uFF08]?\d{1,3}(?:[.)][ \t]|[\u3001\uFF0E\uFF09])|[\u4E00\u4E8C\u4E09\u56DB\u4E94\u516D\u4E03\u516B\u4E5D\u5341]{1,3}\u3001|[\u2460-\u2473]))", "\ue000")
                X = replace(X, r"(?<=\p{L})-\n[ \t]*(?=\p{Ll})", "")
                X = replace(X, r"(?<=[\p{script=Han}\u3001-\u301B\uFF01-\uFF60\u2019\u201D])\n[ \t]*(?=[\p{script=Han}\u3001-\u301B\uFF01-\uFF60\u2018\u201C])", "")
                X = replace(X, r"[ \t]*\n[ \t]*", " ")
                setv("整理好的文字", replace(X, "\ue000", "\n"))

    # ---- 5. hand over the result --------------------------------------------------
    with If(w, MODE, IS, "test") as t:
        POOR = "这台设备上只能用简易模式。请把这个画面截图发给 Claude。"
        if compat:
            with If(w, OUT, IS, EXPECT) as i: say("一切正常 ✓", "去 PDF 里拷贝一段文字，再回来点我。"); i.otherwise(); say("可以用，但效果会差一些", POOR)
        else:
            KEY = txt("试用过 ", w.add("getdevicedetails", "设备型号", WFDeviceDetail="Device Model"))
            with If(w, w.add("getstoredcontent", "试用过", WFStoredContentKey=KEY), HAS) as i:
                say("现在没有要整理的文字", "先去 PDF 里拷贝一段，再点我。")
                i.otherwise()                                 # the very first time on this device
                w.add("setstoredcontent", None, WFStoredContentKey=KEY, WFInput="1")
                say("整理PDF文字", "以后整理好了，会像这样提醒你。")
                with If(w, OUT, IS, EXPECT) as j: alert("一切正常 ✓", "下一步：去 PDF 里拷贝一段文字，再回来点我一次。\n\n如果弹出询问，请选 Always Allow（始终允许）。"); j.otherwise(); alert("可以用，但效果会差一些", POOR)
        t.otherwise()
        with If(w, OUT, HASNT):                                # shared text is always copied, by the same action: permission is remembered per action
            with If(w, MODE, IS, "share"): setv("整理好的文字", RAW); setv("本来就整齐", MODE)
        with If(w, OUT, HAS) as i:
            copy(OUT)
            if not compat: store("last", w.add("hash", "新的指纹", WFInput=att(OUT), WFHashType="MD5"))
            with If(w, MODE, IS, "share"):
                with If(w, TIDY, HAS) as j: say("已拷贝 ✓", "这段文字本来就很整齐。"); j.otherwise(); say("已整理并拷贝 ✓", "去要用的地方粘贴就行。")
            with If(w, MODE, IS, "tap"): say("已整理好 ✓", "直接粘贴就行。")
            with If(w, MODE, IS, "auto"):
                with If(w, SHOW, IS, "开"): say("已整理好 ✓", "直接粘贴就行。")
            i.otherwise()
            with If(w, MODE, IS, "tap"): say("不用整理 ✓", "这段文字没有多余的换行，直接粘贴就行。")
show()

if dry: stop()
over = dict(WFWorkflowTypes=["ActionExtension"], WFWorkflowInputContentItemClasses=["WFStringContentItem", "WFRichTextContentItem"] + ([] if compat else ["WFAppContentItem"]),
            WFWorkflowIcon={"WFWorkflowIconStartColor": 431817727, "WFWorkflowIconGlyphNumber": 59726})
if not compat:
    t = app_trigger("closed", [("com.apple.calculator", "Calculator")] if debug else [("com.apple.Preview", "Preview")], NAME)
    t["WFTriggerSerializedParameters"]["WFSelectedApps"] = t["WFTriggerSerializedParameters"]["WFSelectedApps"][0]      # one app: stored the way the app itself does it
    over["WFWorkflowTriggers"] = [t]
w.save(out_path, **over)
print(NAME, len(w.a), "actions, page", len(page), "characters")
