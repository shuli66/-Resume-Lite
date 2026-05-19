<div align="center">

# 简履 Resume Lite

一个专注核心体验的轻量级简历制作工具。

选模板、填内容、传头像、看预览、导出简历，把不相关的登录、会员、签到、评论和后台能力都收起来。

[![Vue](https://img.shields.io/badge/Vue-3.x-42b883?style=flat-square&logo=vue.js)](https://vuejs.org/)
[![Vite](https://img.shields.io/badge/Vite-7.x-646cff?style=flat-square&logo=vite)](https://vitejs.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178c6?style=flat-square&logo=typescript)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-local-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](./LICENSE)

</div>

## 项目简介

**简履 Resume Lite** 是基于 [Hacker233/resume-design](https://github.com/Hacker233/resume-design) 二次改写的本地化简历制作项目，感谢原作者的优秀开源工作。本项目的 README 展示结构也参考了原项目说明文档，在此一并致谢。

当前版本更适合个人本地使用、课程项目展示、简历编辑器学习和二次开发参考。项目保留简历制作的核心链路，弱化与简历制作无关的业务模块，让使用者可以更直接地完成一份简历。

## 功能亮点

- **模板选择**：从内置简历模板中选择合适样式，一键进入编辑器。
- **在线编辑**：支持基础信息、教育经历、项目经历、工作经历、技能、自我评价等模块编辑。
- **头像上传**：支持本地图片上传并在简历中实时展示。
- **草稿保存**：本地 SQLite 保存简历草稿，无需登录注册。
- **多格式导出**：支持 PDF、PNG、Markdown、JSON 等导出方式。
- **本地后端**：内置 FastAPI 后端，负责模板数据、草稿存储、上传和导出。
- **一键启动**：Windows 下运行 `start-local.cmd`，关闭 CMD 窗口即可停止服务。

## 项目截图

### 首页

![首页](./docs/images/home.png)

### 模板列表

![模板列表](./docs/images/templates.png)

### 制作简历 / 在线编辑器

![制作简历 / 在线编辑器](./docs/images/designer.png)

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 前端框架 | Vue 3、TypeScript、Vite |
| UI 与状态 | Element Plus、Pinia、Vue Router |
| 富文本/编辑 | WangEditor、CodeMirror、vuedraggable |
| 导出能力 | Playwright、浏览器 PDF/截图能力 |
| 后端服务 | FastAPI、SQLAlchemy、SQLite |
| 本地文件 | 静态文件服务、头像/图片上传 |

## 快速开始

### 环境要求

- Node.js 18+，推荐 20+
- pnpm 9+
- Python 3.8+
- Windows 用户可直接使用项目内启动脚本

### 安装依赖

```bash
pnpm install
```

后端依赖会在首次运行 `start-local.cmd` 时自动安装到 `backend/venv`。也可以手动安装：

```bash
cd backend
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
venv\Scripts\python -m playwright install chromium
```

### 启动项目

Windows 推荐直接运行：

```bash
start-local.cmd
```

启动后访问：

```text
前端：http://127.0.0.1:8888
后端：http://127.0.0.1:3399
```

关闭启动脚本所在 CMD 窗口，前后端服务会一起停止。

### 手动启动

```bash
# 后端
cd backend
venv\Scripts\python -m uvicorn main:app --host 127.0.0.1 --port 3399

# 前端
pnpm dev
```

### 构建前端

```bash
pnpm run build:spa
```

## 项目结构

```text
Resume-Lite/
├── backend/                    # 本地 FastAPI 后端
│   ├── routers/                # 模板、草稿、上传、导出接口
│   ├── database.py             # SQLite 数据模型
│   └── main.py                 # 后端入口
├── docs/images/                # README 展示截图
├── public/static/              # 公开静态资源与模板元数据
├── src/
│   ├── views/index/            # 首页
│   ├── views/template/         # 模板列表
│   ├── views/designerResume/   # 核心简历设计器
│   ├── views/resume/           # 我的简历
│   ├── views/PdfPreview/       # PDF/PNG 预览导出
│   ├── http/                   # API 请求
│   ├── store/                  # Pinia 状态
│   └── utils/                  # 通用工具
├── start-local.cmd             # Windows 一键启动脚本
└── vite.config.ts              # Vite 构建配置
```

## 已简化内容

本项目聚焦简历制作，已经尽量移除或隔离以下非核心能力：

- 登录注册、验证码、权限校验
- 会员、简币、签到、积分
- 评论、社区、数据统计
- 管理后台、组织后台
- PPT/Word/积木设计器等与当前目标无关的入口
- AI 生成、AI 诊断、AI 润色等线上业务入口

部分旧源码目录仍保留在仓库中，主要是为了避免破坏模板渲染、预览导出和历史组件依赖。实际运行入口已经收敛到简历制作主流程。

## 数据说明

- 草稿数据默认保存在 `backend/resume.db`。
- 上传图片默认保存在 `backend/static/uploads/`。
- 以上运行产物已加入 `.gitignore`，不会提交到仓库。
- 若要清空本地数据，停止服务后删除 `backend/resume.db` 即可。

## 鸣谢

本项目由 [Hacker233/resume-design](https://github.com/Hacker233/resume-design) 改写和简化而来，核心设计器、模板体系和大量基础能力来自原项目。感谢原作者和贡献者的开源分享。

本 README 的结构和展示方式也参考了原项目文档，在保留致谢的基础上按当前简化版功能重新整理。

## License

本项目沿用原项目的 MIT License。详见 [LICENSE](./LICENSE)。
