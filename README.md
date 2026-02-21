# 🚀 Tech Board Crawler

**Tech Board Crawler** は、複数の技術情報ソース（Zenn等）から最新のトレンド記事を自動収集し、一元管理・閲覧可能にするためのクローラーおよびダッシュボードシステムです。

## 💡 Architecture & Tech Stack

* **Backend (Crawler):** Python 3.9, `feedparser`, `schedule`
* **Frontend (Dashboard):** Python 3.9, `Streamlit`, `Pandas`
* **Database:** PostgreSQL 16 (Debian Bullseye)
* **Infrastructure:** Docker, Docker Compose

## ⚙️ Key Features

* **堅牢なクローラー設計:** 同期的なRSS取得と、PostgreSQLの `ON CONFLICT DO NOTHING` を活用した冪等性（Idempotency）のあるデータ登録を実装。複数回のスケジュール実行でも重複データが発生しません。
* **セキュア・バイ・デザイン:** DBのパスワードや外部APIのUser-Agentなどのクレデンシャル・環境依存情報はすべて `.env` に分離し、コードベースからハードコーディングを排除しています。
* **コンテナ化によるポータビリティ:** `docker-compose.yml` 一発で、DBからフロントエンドまで完全に独立した環境が立ち上がります。

## 🚀 Quick Start

1. リポジトリをクローンします。
2. `.env.template` をコピーして `.env` を作成し、必要な環境変数を設定します。
3. 以下のコマンドでコンテナを起動します。
   ```bash
   docker compose up -d --build
