# architecture
mychatgpt/
├── backend/
│   ├── ai_service.py
│   ├── requirements.txt
│   ├── .env
│   └── logs/
│
├── frontend/
│   ├── dist/
│
└── nginx/
    └── chat.conf

# .env
OPENAI_API_KEY=sk-xxxxxxxx
OPENAI_MODEL=gpt-4.1-mini
OPENAI_BASE_URL=https://api.openai.com/v1

ACCESS_TOKENS=tokenA,tokenB

LOG_DIR=logs

# install
python3 -m venv venv
source venv/bin/activate
pip3 install fastapi uvicorn openai python-dotenv

# run
cd backend
pip install -r requirements.txt
uvicorn ai_service:app --host 127.0.0.1 --port 8001

# frontend
wget https://github.com/ChatGPTNextWeb/NextChat/archive/refs/tags/v2.16.1.tar.gz
tar zxvf v2.16.1.tar.gz && mv NextChat-2.16.1 frontend && rm v2.16.1.tar.gz

vi frontend/app/store/chat.ts

# create token
openssl rand -hex 32
