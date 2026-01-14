# Speech-to-Text & Summarization Project

This project is a comprehensive web application designed to convert audio files into text (Speech-to-Text), summarize the text, and generate PDF reports.

<img width="1920" height="866" alt="Ekran Görüntüsü (23)" src="https://github.com/user-attachments/assets/ad68904a-e93e-4e37-83ff-2499319dedad" />

## 🛠 Tech Stack

### Backend
- **Python 3.9+**: Core programming language.
- **FastAPI**: High-performance web framework.
- **OpenAI Whisper**: Automatic Speech Recognition (ASR) system.
- **Transformers (Hugging Face)**: For text summarization.
- **FPDF**: For PDF report generation.
- **Uvicorn**: ASGI server.

### Frontend
- **React**: UI library.
- **Vite**: Fast build tool and development server.
- **Axios**: For API requests.
- **CSS Modules**: Modern styling architecture.

---

## 🚀 Local Development Setup

Follow these steps to run the project on your local machine.

### 1. Backend Setup
```bash
cd backend
# Create a virtual environment (Optional but recommended)
python -m venv venv
# Activate on Windows:
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the server (Port 8000)
python main.py
# Or: uvicorn main:app --reload
```

### 2. Frontend Setup
Open a new terminal:
```bash
cd frontend
# Install packages
npm install

# Start development server
npm run dev
```
The application will run at `http://localhost:5173`.

---


## 📂 Project Structure

```bash
stt-project/
├── backend/                 # FastAPI Backend
│   ├── main.py             # Main application entry point
│   ├── requirements.txt    # Python dependencies
│   ├── uploads/            # Temporary storage for uploaded audio
│   └── outputs/            # Generated PDF reports
├── frontend/                # React-Vite Frontend
│   ├── src/                # Source code (Components, Assets)
│   ├── public/             # Static assets
│   └── package.json        # Node.js dependencies
├── Dockerfile              # Docker build instructions
├── docker-compose.yml      # Docker composition config
└── README.md               # Project documentation
```

---

## ☁️ AWS Deployment Guide (Docker & SCP)

Follow these steps to quickly deploy this project on AWS Free Tier (EC2) without using a Container Registry.

### 1. Preparation (AWS Side)
- **EC2 Instance:** Ubuntu 22.04/24.04, t3.micro (Free Tier).
- **Security Group:** Ensure Port 80 (HTTP) and 22 (SSH) are open.
- **Swap Space (CRITICAL):** 1GB RAM is not enough. Run the following on the server:
```bash
sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile && echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```
- **Install Docker:** `sudo apt install docker.io`

### 2. Sending and Running the Project
Run the following commands on your local machine (in the project root):

```powershell
# 1. Quickly package the source code (Excluding unnecessary files)
tar --exclude="node_modules" --exclude="venv" --exclude=".git" --exclude="__pycache__" -cvf source.tar .

# 2. Send to the server
scp -i "your-key.pem" source.tar ubuntu@YOUR_SERVER_IP:~/source.tar
```

Then connect to the server (`ssh -i ...`) and complete the installation:

```bash
# Unpack the archive
mkdir app 
mv source.tar app/ 
cd app
tar -xvf source.tar

# Build and Run
sudo docker build -t stt-app .
sudo docker run -d -p 80:8000 --restart always --name stt-app stt-app
```
Your site is now live at `http://YOUR_SERVER_IP/index.html`!

<img width="1730" height="752" alt="Ekran görüntüsü 2026-01-14 154039" src="https://github.com/user-attachments/assets/24177cc0-bbc0-4b0b-827d-b25073831dbd" />

