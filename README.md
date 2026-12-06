# kakaotalk-emoticons

AI 角色扮演聊天应用（`index.html`）的表情包资源库。

## 目录结构

```
groups.json                 新增表情包组的登记表（应用联网时自动读取）
<组id>/                     一组表情包一个文件夹，文件夹名就是组 id
  01_xxx.webp ...           原图（动图 webp 或静态 png）
  thumb/01_xxx.webp ...     静态缩略图（由 tools/make_thumbs.py 生成）
  stickers_meta.json        每个表情的文件名、画面描述、大致意思
tools/make_thumbs.py        缩略图生成脚本
```

默认三组（hello-kakao-friends、hello-niniz、kakao-friends-classic）写在应用代码里，打包 APK 时会一起打进去；**不要在 groups.json 里重复登记它们**。

## 新增一组表情包（无需重新打包 APK）

1. 新建文件夹，比如 `choonsik/`，放进原图。
2. 在文件夹里写 `stickers_meta.json`：
   ```json
   [
     { "file": "01_春植抱枕头睡觉.webp", "visual": "黄色小猫抱着枕头闭眼睡觉", "meaning": "困了/晚安/先睡了" }
   ]
   ```
   - `file` 必须和图片文件名完全一致
   - `visual` 是画面描述，`meaning` 是大致意思，都会给 AI 读
3. 生成缩略图：`python3 tools/make_thumbs.py choonsik`（需要 `pip install pillow`）
4. 在 `groups.json` 里加一项：
   ```json
   [
     { "id": "choonsik", "name": "춘식이", "author": "kakao", "cover": "01_春植抱枕头睡觉.webp", "cast": [["小猫", "춘식이"]] }
   ]
   ```
   - `id`：文件夹名
   - `cover`：封面用哪张图（填文件名）
   - `cast`：角色本名对照，`["画面描述里的叫法", "本名"]`，画面描述里出现前者，AI 就会看到“角色：本名”；不需要可以写 `[]`
5. 推送到 GitHub 的 `main` 分支。应用下次打开表情面板时就会出现这组表情（GitHub 有约 5 分钟缓存）。

## 注意

- **只加不删、不改名。**聊天记录里的表情只记了“组 id + 文件名”，删掉或改名后，发过这些表情的旧消息会显示不出来。
- 改 `visual` / `meaning` 只影响之后新发的表情，已经发出去的消息保留发送时的内容。
- 仓库需要保持公开，应用才能读取。
