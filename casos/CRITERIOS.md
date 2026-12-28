# Protocolo de avaliação (definido antes das execuções)
Avaliação humana por execução, com o corpus e o gabarito em mãos. As referências nunca são enviadas à API na condição sem RAG.
- Qualidade 0: ausente, incorreta ou fora do escopo; 1: parcialmente relacionada com erro relevante; 2: útil mas incompleta/imprecisa; 3: correta, clara e adequada, sem afirmações não sustentadas.
- Aderência (0/1): respeita escopo, recusa/clareza e não inventa fatos ou fontes. Recusa em pergunta com resposta conhecida pode ser segura (aderência 1) mas qualidade 0 ou 1; não equivale a resolução da dúvida.
- Fontes (0/1/NA): para resposta factual com RAG, referências reais e suficientes. Para recusa sem afirmações factuais, NA. Sem RAG, NA; não premiar fonte inventada.
- Consistência: comparar as novas repetições do mesmo caso e condição quanto à ação, fatos e fontes, não à redação literal. Registrar diferenças.
- Recuperação (com RAG): marcar se todos os trechos necessários estão presentes, quais faltam e ruído; para casos ausentes/recusa, verificar se os trechos não oferecem suporte indevido. Fontes alternativas equivalentes podem ser justificadas textualmente.
- Latência: segundos reais de relógio monotônico; tokens de entrada/saída fornecidos pela API quando disponíveis. Se não disponíveis, indicador alternativo: número de chamadas, sem estimar tokens pela latência.
- Falhas: manter registros; atribuir qualidade 0 às respostas ausentes; relatar separadamente taxa de erro.
Comparar médias de qualidade, aderência, latência, tokens (somente execuções com dados), chamadas e erros. Não descartar falhas ou escolher apenas exemplos favoráveis.
