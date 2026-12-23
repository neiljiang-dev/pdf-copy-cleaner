# PDF Copy Cleaner · 整理 PDF 文字

Copy text from a PDF, paste it without the broken lines. Paragraphs, bullets and numbered lists stay. Works with English and Chinese, on Mac, iPhone and iPad. Everything runs on your device.

从 PDF 拷贝文字，粘贴时不再到处断行。段落、圆点和编号都会保留。支持中文和英文，可用于 Mac、iPhone 和 iPad，全部在本机处理。

| Copied 拷贝到的 | Pasted 粘贴出来的 |
|---|---|
| `• Phones may stay on, but please switch them to`<br>`silent before the talk begins.` | `• Phones may stay on, but please switch them to silent before the talk begins.` |

## iPhone and iPad

Needs iOS / iPadOS 27 to run automatically.

1. Open `ios/PDF-Copy-Cleaner.shortcut` and tap **Add Shortcut**.
2. Copy some text from a PDF, then tap the shortcut once. Choose **Always Allow** when asked.
3. In **Shortcuts › Automation**, turn the shortcut on.

After that, copy in **Preview**, go to the Home Screen, wait for the message, and paste. In other apps, copy and run the shortcut by hand, for example with **Settings › Accessibility › Touch › Back Tap** on iPhone.

On older systems use `ios/PDF-Copy-Cleaner-manual.shortcut`, which you always run by hand.

If the file cannot be imported, build a small version yourself with these six actions: Get Clipboard → URL Encode → URL (paste `ios/manual-url.txt`, then add *URL Encoded Text* at the very end) → Make Markdown from Rich Text → URL Encode (set to **Decode**) → Copy to Clipboard.

## Mac

```bash
bash mac/install_preview_unwrap.sh
```

Only text copied while Preview is in front is changed. To remove it:

```bash
bash mac/install_preview_unwrap.sh off
```

## 中文说明

**iPhone 和 iPad**（自动整理需要系统 27）

1. 打开 `ios/PDF-Copy-Cleaner.shortcut`，点“添加快捷指令”。
2. 从 PDF 拷贝一段文字，点一下这个快捷指令，询问时选“始终允许”。
3. 在“快捷指令 › 自动化”里打开它的开关。

以后在“预览”里拷贝，回到主屏幕，看到提示就可以粘贴。在别的 App 里，拷贝后手动运行一次；iPhone 上可以设成“轻点背面”。系统较旧时，用 `ios/PDF-Copy-Cleaner-manual.shortcut`，每次手动点。

**Mac**：运行 `bash mac/install_preview_unwrap.sh`，卸载时在末尾加 `off`。

## Limits

- It guesses where lines were wrapped, so it is sometimes wrong. Copy again to get the original text.
- Poems, chats and lists with short lines may be joined if you run it on them by hand.
- Tested on a Mac with simulated layouts, and used on an iPad and an Australian iPhone. One iPhone sold in mainland China could not import the shortcut.
- The Mac script still uses an earlier version of the rules in `ios/src/rules.js`.

## Build and test

```bash
osascript -l JavaScript test/check.js
cd ios/src
python3 build.py rules.js out.unsigned.shortcut            # add --compat for the manual version
shortcuts sign --mode anyone -i out.unsigned.shortcut -o PDF-Copy-Cleaner.shortcut
```

`test/test.pdf` has four boxes to copy, each with the result you should see.

Made by Neil Jiang, with help from Claude. Licensed under [MIT](LICENSE).
