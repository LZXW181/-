# 红色教育数字平台

基于暑期三下乡社会实践成果搭建的线上红色教育数字平台。技术栈：Node.js + Express + lowdb + qrcode + multer，纯前端（HTML/CSS/JS），移动端适配。

## 四大模块

1. **双版本红色教学资源库** `resources.html` — AI 数字人 + 真人实拍视频，覆盖长征/大别山/红绿茶文化，支持按主题与版本筛选，每张资源可生成永久科普二维码。
2. **线上红色作品征集通道** `submit.html` — 长期投稿（绘画/作文/短视频），审核后展示。
3. **全国红色作品联展** `exchange.html` — 全国中小学生红色作品共创墙，点赞与精选留言让红色故事传得更远。
4. **C++ 长征党史闯关资源包** `cpp.html` — 免费向合作小学提供程序/题库/教程下载（占位，待替换真实文件）。

## 本地运行

```bash
cd red-platform
npm install
npm start
# 打开 http://localhost:3000
```

可选环境变量：`PORT`（端口）、`BASE_URL`（二维码指向的永久域名，部署后务必设置）。

## 待替换的真实素材清单（用户补充）

- [ ] 6 条资源视频的真实地址（替换 `server.js` 中 resources 的 `videoUrl`，或上传到 `public/assets` 后填路径）
- [ ] 真实的 C++ 闯关程序 / 党史题库 / 课堂教程（替换 `downloads/` 下三个占位文件）
- [ ] 合作小学名单与数量（用于资源分发与下载权限，当前为通用入口）
- [ ] 部署域名（用于二维码永久可访问；当前指向 localhost）

## 后台数据

数据存于 `data/db.json`（lowdb）。作品投稿、联展留言均真实落库，重启不丢失。  
审核后台 `admin.html` 为简易后台，无登录校验，公网部署前请加访问控制。

## 接口一览

- GET  /api/resources?category=\&version=
- GET  /api/resources/:id/qrcode  （永久科普二维码 PNG）
- POST /api/submissions  （multipart：type,author,school,title,content,file）
- GET  /api/submissions?status=approved\&type=
- POST /api/submissions/:id/review  （{status:'approved'|'rejected'}）
- POST /api/submissions/:id/like  （免登录点赞计数）
- POST /api/submissions/:id/comments  （留言，默认不公开，需精选）
- GET  /api/submissions/:id/comments  （管理员取全部待精选留言）
- GET  /api/downloads
