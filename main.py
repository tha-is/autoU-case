import openai
import os
import io
import PyPDF2

from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

# Inicialize o cliente da OpenAI com a nova sintaxe
# A chave de API ainda é lida da variável de ambiente
client = openai.OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

app = FastAPI()

# Adicionando o middleware CORS
origins = ["*"] # Permite requisições de qualquer origem para o seu caso.
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

# Adicione este endpoint para servir o index.html
@app.get("/")
async def serve_index():
    return FileResponse("static/index.html")


# Função que contém a lógica de processamento da IA
def process_with_openai_api(content: str):
    prompt = f"""
Você é um assistente de classificação de e-mails para uma empresa financeira.
Classifique o e-mail abaixo em 'Produtivo' (requer ação/resposta) ou 'Improdutivo' (não requer ação).
Com base na classificação, sugira uma resposta curta e profissional.

E-mail:
Conteúdo: {content}

Formato da Resposta:
Classificação: [Produtivo ou Improdutivo]
Resposta Sugerida: [Texto da resposta]
"""

    # Altere a chamada para a API para usar o cliente e o novo modelo
    # 'Completions' não existe mais. Use 'chat.completions.create'
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "Você é um assistente útil."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=250,
        temperature=0.5,
    )

    # A forma de acessar a resposta também mudou.
    ia_response = response.choices[0].message.content.strip()
    
    lines = ia_response.split('\n')
    classification = ""
    suggested_response = ""

    for line in lines:
        if line.startswith("Classificação:"):
            classification = line.split(":", 1)[1].strip()
        elif line.startswith("Resposta Sugerida:"):
            suggested_response = line.split(":", 1)[1].strip()

    return {
        "classification": classification,
        "suggested_response": suggested_response
    }


# 1. Endpoint para classificar e-mails de texto
class Email(BaseModel):
    subject: str
    body: str

@app.post("/classify-email")
async def classify_email(email: Email):
    content = f"Assunto: {email.subject}\nCorpo: {email.body}"
    try:
        return process_with_openai_api(content)
    except openai.APIError as e:
        return {"error": f"Erro da API da OpenAI: {e}"}
    except Exception as e:
        return {"error": f"Um erro inesperado ocorreu: {e}"}


# 2. Endpoint para processar arquivos
@app.post("/classify-file")
async def classify_file(file: UploadFile = File(...)):
    try:
        if file.filename.endswith(".txt"):
            content = (await file.read()).decode("utf-8")
        elif file.filename.endswith(".pdf"):
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(await file.read()))
            content = "".join([page.extract_text() or "" for page in pdf_reader.pages])
        else:
            return {"error": "Formato de arquivo não suportado. Use .txt ou .pdf"}
            
        return process_with_openai_api(content)
    except openai.APIError as e:
        return {"error": f"Erro da API da OpenAI: {e}"}
    except Exception as e:
        return {"error": f"Um erro inesperado ocorreu: {e}"}