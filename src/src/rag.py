"""
Consulta de protocolos (RAG) - Etapa 3.

Que hace: ante una pregunta en lenguaje natural, busca en data/protocolos
los fragmentos mas relevantes y los devuelve CON su fuente, para que la
respuesta vaya siempre citada.

Entradas: pregunta en texto + archivos .md de data/protocolos
Salidas:  fragmentos relevantes con el nombre del documento de origen

Pasos para completarlo:
1. Cargar los protocolos y trocearlos en fragmentos
2. Puntuar cada fragmento segun su relacion con la pregunta
3. Devolver los mejores, indicando de que documento salen
"""

# TODO: escribe aqui tu codigo
