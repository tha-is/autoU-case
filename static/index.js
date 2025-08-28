// URL rodando localmente.
const API_URL = 'http://127.0.0.1:8001'; 

function showLoading(show) {
    document.getElementById('loading').style.display = show ? 'block' : 'none';
    document.getElementById('error-message').textContent = '';
    document.getElementById('classification-result').textContent = 'N/A';
    document.getElementById('suggested-response').textContent = 'N/A';
}

function showError(message) {
    document.getElementById('error-message').textContent = message;
}

// Função reutilizável para exibir os resultados na tela
function displayResults(data) {
    const classificationElement = document.getElementById('classification-result');
    const responseElement = document.getElementById('suggested-response');
    
    if (classificationElement && responseElement) {
        classificationElement.textContent = data.classification || 'Não classificado';
        responseElement.textContent = data.suggested_response || 'N/A';
    } else {
        console.error('Erro: Elementos de resultado não encontrados no HTML.');
    }
}

async function processText() {
    const fullText = document.getElementById('email-text').value;
    if (!fullText.trim()) {
        showError("Por favor, insira o texto do e-mail.");
        return;
    }

    // Tenta extrair Assunto e Corpo do texto
    const subjectMatch = fullText.match(/Assunto:\s*(.*)/i);
    const bodyMatch = fullText.match(/Corpo:\s*([\s\S]*)/i);

    const subject = subjectMatch ? subjectMatch[1].trim() : 'Sem assunto';
    const body = bodyMatch ? bodyMatch[1].trim() : fullText.trim();

    showLoading(true);

    try {
        const response = await fetch(`${API_URL}/classify-email`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ subject: subject, body: body })
        });
        const data = await response.json();
        console.log(data);

        if (response.ok) {
            displayResults(data);
        } else {
            showError(data.error || 'Ocorreu um erro ao processar o texto.');
        }
    } catch (error) {
        showError('Não foi possível conectar-se ao servidor.');
        console.error('Error:', error);
    } finally {
        showLoading(false);
    }
}

async function processFile() {
    const fileInput = document.getElementById('email-file');
    const file = fileInput.files[0];

    if (!file) {
        showError("Por favor, selecione um arquivo.");
        return;
    }

    showLoading(true);

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(`${API_URL}/classify-file`, {
            method: 'POST',
            body: formData
        });
        const data = await response.json();
        console.log(data);

        if (response.ok) {
            displayResults(data);
        } else {
            showError(data.error || 'Ocorreu um erro ao processar o texto.');
        }
    } catch (error) {
        showError('Não foi possível conectar-se ao servidor.');
        console.error('Error:', error);
    } finally {
        showLoading(false);
    }
}