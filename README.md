# Fix copied PDF text in Apple Preview · 修复苹果“预览”拷贝 PDF 的断行问题

**For Preview on macOS, iOS and iPadOS.**

## The problem

When you copy text from a PDF in Apple's Preview app, every line on the page can end in a line break. Paste it into Notes, Word or a chat, and one paragraph falls apart into many short lines. Bullets and numbered lists break in the middle too. You then have to join the lines by hand.

This project joins those lines for you and keeps real paragraphs, bullets and numbered lists. It works with English and Chinese, and your text stays on your device.

**You copy this in Preview:**

```text
• Phones may stay on, but please switch them to
silent before the talk begins.
```

**You paste this:**

```text
• Phones may stay on, but please switch them to silent before the talk begins.
```

| System | How it works in Preview |
|---|---|
| macOS | Copy, then paste. Nothing else to do. |
| iOS and iPadOS 27 | Copy, go to the Home Screen, wait for the message, then paste. |
| Older iOS and iPadOS | Copy, run the shortcut by hand, then paste. |

## 这个项目解决什么问题

在苹果的“预览”（Preview）里拷贝 PDF 文字时，页面上每一行的末尾都可能带着一个换行。粘贴到备忘录、Word 或聊天窗口里，一段话就断成很多短行，圆点和编号列表也会从中间断开，只能自己一行一行接回去。

这个项目会自动把断开的行接好，保留真正的段落、圆点和编号。支持中文和英文，文字只在你的设备上处理。

| 系统 | 在“预览”里怎么用 |
|---|---|
| macOS | 拷贝，直接粘贴，不用做别的 |
| iOS 和 iPadOS 27 | 拷贝，回到主屏幕，看到提示后粘贴 |
| 更早的 iOS 和 iPadOS | 拷贝，手动点一下快捷指令，再粘贴 |

## Install on Mac

```bash
bash mac/install_preview_unwrap.sh
```

Only text copied while Preview is in front is changed. To remove it:

```bash
bash mac/install_preview_unwrap.sh off
```

## Install on iPhone and iPad

Needs iOS / iPadOS 27 to run automatically.

1. Open `ios/PDF-Copy-Cleaner.shortcut` and tap **Add Shortcut**.
2. Copy some text from a PDF, then tap the shortcut once. Choose **Always Allow** when asked.
3. In **Shortcuts › Automation**, turn the shortcut on.

After that, copy in **Preview**, go to the Home Screen, wait for the message, and paste. In other apps, copy and run the shortcut by hand, for example with **Settings › Accessibility › Touch › Back Tap** on iPhone.

On older systems use `ios/PDF-Copy-Cleaner-manual.shortcut`, which you always run by hand.

If the file cannot be imported, build a small version yourself with these six actions: Get Clipboard → URL Encode → URL (paste `ios/manual-url.txt`, then add *URL Encoded Text* at the very end) → Make Markdown from Rich Text → URL Encode (set to **Decode**) → Copy to Clipboard.

## 中文安装说明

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
