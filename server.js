/**
 * 暑期三下乡 · 红色教育数字平台
 * 轻量后端：Express + lowdb(JSON) + multer(上传) + qrcode(科普二维码)
 */
const express = require('express');
const low = require('lowdb');
const FileSync = require('lowdb/adapters/FileSync');
const multer = require('multer');
const QRCode = require('qrcode');
const path = require('path');
const fs = require('fs');
const crypto = require('crypto');

// 管理员登录保护（P0 安全）
// 优先读环境变量 ADMIN_PASS，部署后用环境变量覆盖即可改密码，无需改代码
const ADMIN_PASS = process.env.ADMIN_PASS || '86829114';
const adminSessions = new Map(); // token -> { createdAt }

function bearerToken(req) {
  const auth = req.headers.authorization || '';
  return auth.startsWith('Bearer ') ? auth.slice(7) : '';
}
function requireAdmin(req, res, next) {
  const token = bearerToken(req);
  if (!token || !adminSessions.has(token)) {
    return res.status(401).json({ error: '未登录或登录已失效' });
  }
  next();
}
// 作品征集页只读"已通过"作品，保持公开；其余状态（待审/已拒绝）需登录
function requireAdminForNonPublic(req, res, next) {
  const status = req.query.status || 'approved';
  if (status === 'approved') return next();
  const token = bearerToken(req);
  if (!token || !adminSessions.has(token)) {
    return res.status(401).json({ error: '未登录或登录已失效' });
  }
  next();
}

const app = express();
const PORT = process.env.PORT || 3000;
const BASE_URL = process.env.BASE_URL || `http://localhost:${PORT}`;

// ---------- 目录准备 ----------
const root = __dirname;
const dataDir = path.join(root, 'data');
const uploadsDir = path.join(dataDir, 'uploads');
const downloadsDir = path.join(root, 'downloads');
const videosDir = path.join(root, 'videos');     // 服务器托管的视频
const galleryDir = path.join(root, 'gallery');   // 图库图片
[dataDir, uploadsDir, downloadsDir, videosDir, galleryDir].forEach(d => {
  if (!fs.existsSync(d)) fs.mkdirSync(d, { recursive: true });
});

// ---------- 数据库 ----------
const adapter = new FileSync(path.join(dataDir, 'db.json'));
const db = low(adapter);
db.defaults({
  resources: [
    // 重走长征路（红二十五军 · 全系列 AI 数字人）
    { id: 'r1', title: '第一期：花山寨定策', category: 'changzheng', version: 'ai', series: '重走红二十五军长征路', videoUrl: '/videos/01.mp4', desc: '由 AI 数字人讲述北上开辟新的革命根据地，适合小学课堂科普。' },
    { id: 'r2', title: '第二期：红二十五军正式出征', category: 'changzheng', version: 'ai', series: '重走红二十五军长征路', videoUrl: '/videos/02.mp4', desc: '由 AI 数字人讲述“从古银杏树下走出的长征路”。' },
    { id: 'r3', title: '第三期：英雄母亲何大妈', category: 'changzheng', version: 'ai', series: '重走红二十五军长征路', videoUrl: '/videos/03.mp4', desc: 'AI 数字人解读“何大妈与红军战士的军民情谊”。' },
    { id: 'r4', title: '第四期：寻访北安茶场', category: 'changzheng', version: 'ai', series: '重走红二十五军长征路', videoUrl: '/videos/04.mp4', desc: '跟寻 AI 数字人探寻一段藏在大别山茶山间的红色往事。' },
    // 大别山往事（全系列 AI 数字人）
    { id: 'r5', title: '老区来信：珍藏岁月里的大别山记忆', category: 'dabie', version: 'ai', series: '大别山往事', videoUrl: '/videos/1.mp4', desc: '解读革命前辈致新县政府书信，回望战火摧残下文物流失的往事，感悟先辈守护革命历史的赤诚情怀。' },
    { id: 'r6', title: '革命家书：破除旧观念 树立劳动初心', category: 'dabie', version: 'ai', series: '大别山往事', videoUrl: '/videos/2.mp4', desc: '解读红色家书，批判轻视劳动、追求个人前途的封建思想，倡导平等劳动、艰苦奋斗的价值理念。' },
    { id: 'r7', title: '森林中的红军医院：硝烟里的战地温情', category: 'dabie', version: 'ai', series: '大别山往事', videoUrl: '/videos/3.mp4', desc: '回忆文章，再现鄂豫皖苏区红军战士强忍伤痛、战地战友相互扶持的艰苦革命岁月。' },
    { id: 'r8', title: '大别山往事:回忆雪山草地行军记，翻越夹金山的长征壮歌', category: 'dabie', version: 'ai', series: '大别山往事', videoUrl: '/videos/4.mp4', desc: '讲述长征亲历回忆，再现红军身着单衣勇闯夹金山，克服严寒险阻、艰难翻越雪山的不朽征程。' },
    { id: 'r9', title: '回顾长征：漫漫征途铸就不朽丰碑', category: 'dabie', version: 'ai', series: '大别山往事', videoUrl: '/videos/5.mp4', desc: '梳理长征历史背景，讲述二万五千里伟大征程，感悟红军坚韧不屈的革命精神。' },
    { id: 'r10', title: '"列宁号"：河滩擒敌机的苏区传奇', category: 'dabie', version: 'ai', series: '大别山往事', videoUrl: '/videos/6.mp4', desc: '讲述黄锦思笔下的红色往事，再现鄂豫皖苏区赤卫队与群众俘获敌机，诞生红军首架飞机“列宁号”的历史故事。' },
    // 茶文化（真人实拍）
    { id: 'r11', title: '信阳毛尖：一部流淌在淮河之畔的绿色史诗', category: 'teaculture', version: 'real', videoUrl: 'https://v.douyin.com/3DP2cepSv8M/', desc: '讲述一场跨越千年的山水对话与匠心修行。' }
  ],
  // 作品联展（原"作品征集"与"三省交流"合并）：region 为自由地区，likes 点赞数，comments 留言（仅 featured 公开）
  submissions: [
    { id: 's1', type: 'essay', author: '小明', school: '湖北红安某小学', region: '湖北·红安', title: '我心中的长征', content: '长征是一首永不褪色的歌。红军叔叔翻雪山、过草地，用双脚走出了新中国。我要把这种不怕困难的精神用到学习中。', fileUrl: null, status: 'approved', createdAt: '2026-07-28', likes: 12, comments: [] },
    { id: 's2', type: 'essay', author: '小宇', school: '湖北红安某小学', region: '湖北·红安', title: '黄麻起义纪念园研学记', content: '这次研学我去了黄麻起义纪念园，才知道家乡竟有这么多英雄故事，红军叔叔真了不起！', fileUrl: null, status: 'approved', createdAt: '2026-07-20', likes: 8, comments: [
      { id: 'c1', author: '辅导员老师', content: '写得真好，红安的红色故事值得我们永远铭记。', createdAt: '2026-07-21', featured: true }
    ] },
    { id: 's3', type: 'essay', author: '妞妞', school: '河南新县某小学', region: '河南·新县', title: '大别山下的感悟', content: '大别山很高，但红军叔叔爬得更高。我要把这种精神用到每天的学习里。', fileUrl: null, status: 'approved', createdAt: '2026-07-22', likes: 5, comments: [] },
    { id: 's4', type: 'essay', author: '小皖', school: '安徽金寨某小学', region: '安徽·金寨', title: '将军县里长大', content: '金寨是将军县，听了讲解我特别自豪，长大也要建设家乡。', fileUrl: null, status: 'approved', createdAt: '2026-07-25', likes: 6, comments: [] }
  ],
  downloads: [
    { id: 'd1', name: '长征党史闯关小程序（Windows版）', desc: 'C++ 编写的长征党史闯关小程序可执行程序，双击即玩。', fileUrl: '/downloads/cpp-longmarch-win.zip', size: '48 KB' },
    { id: 'd2', name: '配套党史题库', desc: '覆盖长征、大别山等主题的党史闯关题库（含答案）。', fileUrl: '/downloads/longmarch-question-bank.docx', size: '17 KB' },
    { id: 'd3', name: '课堂使用教程', desc: '面向小学教师的课堂使用说明与教学建议。', fileUrl: '/downloads/cpp-classroom-guide.pdf', size: '57 KB' }
  ]
}).write();

// ---------- 中间件 ----------
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(express.static(path.join(root, 'public')));
app.use('/uploads', express.static(uploadsDir));
app.use('/downloads', express.static(downloadsDir));
app.use('/videos', express.static(videosDir));
app.use('/gallery', express.static(galleryDir));

// ---------- 上传 ----------
const storage = multer.diskStorage({
  destination: (req, file, cb) => cb(null, uploadsDir),
  filename: (req, file, cb) => {
    const ext = path.extname(file.originalname) || '';
    cb(null, Date.now() + '-' + Math.round(Math.random() * 1e9) + ext);
  }
});
const upload = multer({ storage, limits: { fileSize: 80 * 1024 * 1024 } });

const newId = (p) => p + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);

// ================= API =================
// 模块一：资源库
app.get('/api/resources', (req, res) => {
  let list = db.get('resources').value();
  if (req.query.category) list = list.filter(r => r.category === req.query.category);
  if (req.query.version) list = list.filter(r => r.version === req.query.version);
  res.json(list);
});

app.get('/api/resources/:id', (req, res) => {
  const r = db.get('resources').find({ id: req.params.id }).value();
  if (!r) return res.status(404).json({ error: 'not found' });
  res.json(r);
});

// 永久科普二维码
app.get('/api/resources/:id/qrcode', (req, res) => {
  const r = db.get('resources').find({ id: req.params.id }).value();
  if (!r) return res.status(404).json({ error: 'not found' });
  // 用实际访问域名生成，确保手机扫码能打开（而非写死的 localhost）
  const proto = (req.secure || req.headers['x-forwarded-proto'] === 'https') ? 'https' : 'http';
  const host = req.get('host') || BASE_URL.replace(/^https?:\/\//, '');
  const target = `${proto}://${host}/resources.html?rid=${req.params.id}`;
  QRCode.toBuffer(target, { width: 320, margin: 2 }, (err, buf) => {
    if (err) return res.status(500).json({ error: 'qr error' });
    res.type('png').send(buf);
  });
});

// 模块二：作品征集
app.post('/api/submissions', upload.single('file'), (req, res) => {
  const { type, author, school, region, title, content } = req.body;
  if (!type || !author || !title) return res.status(400).json({ error: '缺少必要字段' });
  const item = {
    id: newId('s'),
    type,
    author,
    school: school || '',
    region: region || '',
    title,
    content: content || '',
    fileUrl: req.file ? '/uploads/' + req.file.filename : null,
    status: 'pending',
    createdAt: new Date().toISOString().slice(0, 10),
    likes: 0,
    comments: []
  };
  db.get('submissions').push(item).write();
  res.json({ ok: true, id: item.id });
});

app.get('/api/submissions', requireAdminForNonPublic, (req, res) => {
  const isAdmin = !!adminSessions.has(bearerToken(req));
  let list = db.get('submissions').value();
  const status = req.query.status || 'approved';
  list = list.filter(s => s.status === status);
  if (req.query.type) list = list.filter(s => s.type === req.query.type);
  if (req.query.region) list = list.filter(s => (s.region || '').includes(req.query.region));
  list.sort((a, b) => (a.createdAt < b.createdAt ? 1 : -1));
  // 公开端只返回"已精选"的留言，未审核内容不外露（未成年人内容安全）
  if (!isAdmin) {
    list = list.map(s => ({ ...s, comments: (s.comments || []).filter(c => c.featured) }));
  }
  res.json(list);
});

// 管理员登录（校验密码，返回 token）
app.post('/api/admin/login', (req, res) => {
  const { password } = req.body;
  if (password !== ADMIN_PASS) return res.status(401).json({ error: '密码错误' });
  const token = crypto.randomBytes(24).toString('hex');
  adminSessions.set(token, { createdAt: Date.now() });
  res.json({ ok: true, token });
});

// 审核（需管理员登录）
app.post('/api/submissions/:id/review', requireAdmin, (req, res) => {
  const { status } = req.body;
  if (!['approved', 'rejected'].includes(status)) return res.status(400).json({ error: 'status invalid' });
  const item = db.get('submissions').find({ id: req.params.id }).assign({ status }).write();
  if (!item) return res.status(404).json({ error: 'not found' });
  res.json({ ok: true });
});

// 模块三（合并）：全国红色作品联展 —— 点赞 / 留言 / 留言精选
// 点赞（免登录简单计数）
app.post('/api/submissions/:id/like', (req, res) => {
  const item = db.get('submissions').find({ id: req.params.id }).value();
  if (!item) return res.status(404).json({ error: 'not found' });
  db.get('submissions').find({ id: req.params.id }).assign({ likes: (item.likes || 0) + 1 }).write();
  const updated = db.get('submissions').find({ id: req.params.id }).value();
  res.json({ ok: true, likes: updated.likes });
});

// 留言（保存为待精选，featured=false；未精选不对外展示）
app.post('/api/submissions/:id/comments', (req, res) => {
  const { author, content } = req.body;
  if (!content || !content.trim()) return res.status(400).json({ error: '留言内容不能为空' });
  const item = db.get('submissions').find({ id: req.params.id }).value();
  if (!item) return res.status(404).json({ error: 'not found' });
  const c = {
    id: newId('c'),
    author: (author || '匿名少年').toString().slice(0, 20),
    content: content.trim().slice(0, 200),
    createdAt: new Date().toISOString().slice(0, 10),
    featured: false
  };
  db.get('submissions').find({ id: req.params.id }).get('comments').push(c).write();
  res.json({ ok: true });
});

// 管理员：拉取全部留言（用于"留言精选"面板）
app.get('/api/admin/comments', requireAdmin, (req, res) => {
  const subs = db.get('submissions').value();
  const out = [];
  for (const s of subs) {
    for (const c of (s.comments || [])) {
      out.push({ id: c.id, workId: s.id, workTitle: s.title, author: c.author, content: c.content, createdAt: c.createdAt, featured: c.featured });
    }
  }
  out.sort((a, b) => (a.createdAt < b.createdAt ? 1 : -1));
  res.json(out);
});

// 管理员：精选 / 取消精选某条留言
app.post('/api/admin/comments/:id/feature', requireAdmin, (req, res) => {
  const { featured } = req.body;
  const subs = db.get('submissions').value();
  for (const s of subs) {
    const idx = (s.comments || []).findIndex(x => x.id === req.params.id);
    if (idx >= 0) {
      db.get('submissions').find({ id: s.id }).get('comments').get(idx).assign({ featured: !!featured }).write();
      return res.json({ ok: true });
    }
  }
  res.status(404).json({ error: 'not found' });
});

// 模块四：C++ 资源包
app.get('/api/downloads', (req, res) => {
  res.json(db.get('downloads').value());
});

// 健康检查
app.get('/api/health', (req, res) => res.json({ ok: true }));

app.listen(PORT, () => {
  console.log(`红色教育数字平台已启动: http://localhost:${PORT}`);
});
