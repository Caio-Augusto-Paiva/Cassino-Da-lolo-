document.addEventListener('DOMContentLoaded', () => {
    // Inicialização
    const dataInput = document.getElementById('data-jogo');
    const inputsContainer = document.getElementById('numeros-container');
    const entries = inputsContainer.querySelectorAll('input');
    const chartCanvas = document.getElementById('rankingChart');
    let chartInstance = null;

    // Coloca a data atual
    const hoje = new Date();
    dataInput.value = hoje.toLocaleDateString('pt-BR');

    // Funções auxiliares
    const getDB = () => JSON.parse(localStorage.getItem('mega_db') || '[]');
    const setDB = (data) => localStorage.setItem('mega_db', JSON.stringify(data));

    // Importar dados iniciais se o banco estiver vazio
    if (typeof initialData !== 'undefined' && getDB().length === 0) {
        setDB(initialData);
        console.log("Banco de dados inicial importado do SQLite com sucesso!");
    }

    // Botão Surpresinha
    document.getElementById('btn-surpresinha').addEventListener('click', () => {
        const nums = [];
        while(nums.length < 6){
            const n = Math.floor(Math.random() * 60) + 1;
            if(nums.indexOf(n) === -1) nums.push(n);
        }
        nums.sort((a, b) => a - b);
        
        entries.forEach((input, index) => {
            input.value = nums[index].toString().padStart(2, '0');
        });
    });

    // Botão Dado Individual
    // (As funções são chamadas via onclick no HTML, mas vamos ligar a lógica global aqui se quisermos, 
    //  mas deixamos o onclick chamando a função global window.gerarAleatorioIndividual para simplicidade)
    window.gerarAleatorioIndividual = (index) => {
        const num = Math.floor(Math.random() * 60) + 1;
        entries[index].value = num.toString().padStart(2, '0');
    };

    // Botão Salvar
    document.getElementById('btn-salvar').addEventListener('click', () => {
        const dataStr = dataInput.value.trim();
        
        // Validação Data
        if(!dataStr) {
            alert("ERRO: A data do jogo é obrigatória!");
            return;
        }
        // Validação regex simples DD/MM/AAAA
        if(!/^\d{2}\/\d{2}\/\d{4}$/.test(dataStr)) {
            alert("Data inválida. Use o formato DD/MM/AAAA.");
            return;
        }

        // Validação Números
        const numerosParaSalvar = [];
        for(let input of entries) {
            const val = input.value.trim();
            if(!val) {
                alert("ERRO: Todos os 6 números devem ser preenchidos!");
                return;
            }
            const num = parseInt(val, 10);
            if(isNaN(num)) {
                alert(`O valor '${val}' não é um número válido.`);
                return;
            }
            if(num < 1 || num > 60) {
                alert(`O número ${num} é inválido. Digite apenas entre 01 e 60.`);
                return;
            }
            numerosParaSalvar.push(num.toString().padStart(2, '0'));
        }

        // Salvar no "Banco" (localStorage)
        const db = getDB();
        numerosParaSalvar.forEach(n => {
            db.push({ valor: n, data: dataStr });
        });
        setDB(db);

        alert("6 números e data salvos no Storage!");
        
        // Limpar campos
        entries.forEach(input => input.value = '');
    });

    // Botão Ranking
    document.getElementById('btn-ranking').addEventListener('click', () => {
        const db = getDB();
        if(db.length === 0) {
            alert("Banco de dados vazio.");
            return;
        }

        // Calcular frequências
        const contagem = {};
        db.forEach(registro => {
            const val = registro.valor;
            contagem[val] = (contagem[val] || 0) + 1;
        });

        // Converter para array e ordenar
        const ranking = Object.keys(contagem).map(num => {
            return { numero: num, qtd: contagem[num] };
        });
        
        // Ordenar decrescente pela quantidade
        ranking.sort((a, b) => b.qtd - a.qtd);

        // Pegar top 10
        const top10 = ranking.slice(0, 10);

        const labels = top10.map(item => item.numero);
        const dataValues = top10.map(item => item.qtd);

        // Exibir a seção do gráfico
        const chartSection = document.getElementById('chart-section');
        chartSection.classList.remove('hidden');
        chartSection.style.display = 'block';

        // Destruir gráfico anterior se existir
        if(chartInstance) {
            chartInstance.destroy();
        }

        // Criar Chart
        const ctx = chartCanvas.getContext('2d');
        chartInstance = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Vezes que apareceu',
                    data: dataValues,
                    backgroundColor: '#2c3e50'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        }
                    }
                },
                onClick: (evt, activeElements) => {
                    if (activeElements.length > 0) {
                        const index = activeElements[0].index;
                        const numeroClicado = labels[index];
                        mostrarHistorico(numeroClicado);
                    }
                }
            }
        });
    });

    // Funcionalidade do Modal
    const modal = document.getElementById('modal-datas');
    const closeBtn = document.querySelector('.close-modal');
    const modalTitle = document.getElementById('modal-title');
    const modalBody = document.getElementById('modal-body');

    function mostrarHistorico(numero) {
        const db = getDB();
        // Filtrar registros desse número
        // Precisamos inverter a ordem para pegar os últimos primeiro? O Python faz ORDER BY id DESC.
        // Como no array pushamos no final, inverter o array dá a ordem do mais recente para o mais antigo.
        const registrosDoNumero = db.filter(r => r.valor === numero).reverse();
        const datas = registrosDoNumero.map(r => r.data);

        modalTitle.textContent = `Histórico: ${numero}`;
        
        let texto = "";
        if(datas.length > 0) {
            texto += `Datas sorteadas para o número ${numero}:\n\n`;
            // Pegar as 20 últimas (que já estão no começo do array invertido)
            const ultimas20 = datas.slice(0, 20);
            texto += ultimas20.join('\n');
            
            if(datas.length > 20) {
                texto += `\n...e mais ${datas.length - 20} datas.`;
            }
        } else {
            texto = `O número ${numero} não tem datas registradas.`;
        }

        modalBody.textContent = texto;
        
        modal.classList.remove('hidden');
        modal.classList.add('show');
        modal.style.display = 'flex'; // Override CSS hidden
    }

    closeBtn.onclick = function() {
        modal.classList.remove('show');
        modal.classList.add('hidden');
        modal.style.display = 'none';
    }

    window.onclick = function(event) {
        if (event.target == modal) {
            modal.classList.remove('show');
            modal.classList.add('hidden');
            modal.style.display = 'none';
        }
    }
});
