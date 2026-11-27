# Evidências reais dos testes HTTP

Execução: 2026-11-26T15:46:51-03:00 (America/Fortaleza).

Ambiente: Windows 11; Python 3.14.10; Spring Boot 4.2.0; porta 8080.

Versão real do Java:

```text
openjdk version "25.0.5.1" 2026-11-17 LTS
OpenJDK Runtime Environment Temurin-25.0.5.1+2 (build 25.0.5.1+2-LTS)
OpenJDK 64-Bit Server VM Temurin-25.0.5.1+2 (build 25.0.5.1+2-LTS, mixed mode, sharing)
```

Cliente: Python, biblioteca padrão urllib. Os corpos e cabeçalhos abaixo foram capturados das respostas HTTP reais.

Banco H2 em arquivo novo e exclusivo em target/verificacao-*/banco/livros. O banco ./data/livros não é alterado.

Os itens 1 a 10 são os testes obrigatórios. O item 11 compara todos os dados após encerrar e iniciar outro processo Java.

Para provocar a falha de persistência, somente o banco de teste recebeu CHECK (ano <> 1800) via H2 Shell, com o servidor parado. A resposta 500 e o detalhe no log foram verificados.

Resultado geral: APROVADO; 31 requisições registradas.

## 1. GET com os três livros iniciais e quantidade

```http
GET /livros HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 312
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"quantidade":3,"livros":[{"titulo":"Harry Potter e a Pedra Filosofal","autor":"J. K. Rowling","ano":1997,"genero":"Fantasia","id":1},{"titulo":"O Hobbit","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia","id":2},{"titulo":"Dom Casmurro","autor":"Machado de Assis","ano":1899,"genero":"Romance","id":3}]}
```

Resultado: APROVADO.

## 2. POST cria um livro

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Senhor dos Anéis", "autor": "J. R. R. Tolkien", "ano": 1954, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 201
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia","id":4}
```

Resultado: APROVADO.

## 3. GET contém o livro criado

```http
GET /livros HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 410
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"quantidade":4,"livros":[{"titulo":"Harry Potter e a Pedra Filosofal","autor":"J. K. Rowling","ano":1997,"genero":"Fantasia","id":1},{"titulo":"O Hobbit","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia","id":2},{"titulo":"Dom Casmurro","autor":"Machado de Assis","ano":1899,"genero":"Romance","id":3},{"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia","id":4}]}
```

Resultado: APROVADO.

## 4. PUT atualiza o livro 2

```http
PUT /livros/2 HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Hobbit: edição revisada", "autor": "J. R. R. Tolkien", "ano": 1937, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 105
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"titulo":"O Hobbit: edição revisada","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia","id":2}
```

Resultado: APROVADO.

## 5. GET confirma a atualização

```http
GET /livros HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 429
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"quantidade":4,"livros":[{"titulo":"Harry Potter e a Pedra Filosofal","autor":"J. K. Rowling","ano":1997,"genero":"Fantasia","id":1},{"titulo":"O Hobbit: edição revisada","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia","id":2},{"titulo":"Dom Casmurro","autor":"Machado de Assis","ano":1899,"genero":"Romance","id":3},{"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia","id":4}]}
```

Resultado: APROVADO.

## 6. DELETE exclui o livro 3 com confirmação

```http
DELETE /livros/3 HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 43
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"mensagem":"Livro excluído com sucesso."}
```

Resultado: APROVADO.

## 7. GET confirma a exclusão

```http
GET /livros HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 339
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"quantidade":3,"livros":[{"titulo":"Harry Potter e a Pedra Filosofal","autor":"J. K. Rowling","ano":1997,"genero":"Fantasia","id":1},{"titulo":"O Hobbit: edição revisada","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia","id":2},{"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia","id":4}]}
```

Resultado: APROVADO.

## 8. PUT em id inexistente

```http
PUT /livros/9999 HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Hobbit: edição revisada", "autor": "J. R. R. Tolkien", "ano": 1937, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 404
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"mensagem":"Livro não encontrado."}
```

Resultado: APROVADO.

## 9. DELETE em id inexistente

```http
DELETE /livros/9999 HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 404
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"mensagem":"Livro não encontrado."}
```

Resultado: APROVADO.

## 10. POST sem titulo obrigatório

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"autor": "Autor de teste", "ano": 2020, "genero": "Romance"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:06 GMT
Connection: close

{"mensagem":"O campo titulo é obrigatório e não pode ficar em branco."}
```

Resultado: APROVADO.

## 11. Reinicialização preserva os registros sem duplicar a carga inicial

```http
GET /livros HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 339
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"quantidade":3,"livros":[{"titulo":"Harry Potter e a Pedra Filosofal","autor":"J. K. Rowling","ano":1997,"genero":"Fantasia","id":1},{"titulo":"O Hobbit: edição revisada","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia","id":2},{"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia","id":4}]}
```

Resultado: APROVADO.

## 12. JSON malformado

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo":
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"Corpo inválido. Envie um objeto JSON com titulo, autor, ano inteiro e genero nos tipos corretos."}
```

Resultado: APROVADO.

## 13. PUT sem todos os campos obrigatórios

```http
PUT /livros/2 HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "Incompleto"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"O campo autor é obrigatório e não pode ficar em branco."}
```

Resultado: APROVADO.

## 14. Texto composto somente de espaços

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "   ", "autor": "J. R. R. Tolkien", "ano": 1954, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"O campo titulo é obrigatório e não pode ficar em branco."}
```

Resultado: APROVADO.

## 15. Campo obrigatório nulo

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Senhor dos Anéis", "autor": null, "ano": 1954, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"O campo autor é obrigatório e não pode ficar em branco."}
```

Resultado: APROVADO.

## 16. Ano zero

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Senhor dos Anéis", "autor": "J. R. R. Tolkien", "ano": 0, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"O campo ano deve ser maior que zero e não pode ser futuro."}
```

Resultado: APROVADO.

## 17. Ano negativo

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Senhor dos Anéis", "autor": "J. R. R. Tolkien", "ano": -1, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"O campo ano deve ser maior que zero e não pode ser futuro."}
```

Resultado: APROVADO.

## 18. Ano futuro

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Senhor dos Anéis", "autor": "J. R. R. Tolkien", "ano": 2027, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"O campo ano deve ser maior que zero e não pode ser futuro."}
```

Resultado: APROVADO.

## 19. Ano fracionário

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Senhor dos Anéis", "autor": "J. R. R. Tolkien", "ano": 1997.5, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"Corpo inválido. Envie um objeto JSON com titulo, autor, ano inteiro e genero nos tipos corretos."}
```

Resultado: APROVADO.

## 20. Ano com tipo inválido

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Senhor dos Anéis", "autor": "J. R. R. Tolkien", "ano": "1997", "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"Corpo inválido. Envie um objeto JSON com titulo, autor, ano inteiro e genero nos tipos corretos."}
```

Resultado: APROVADO.

## 21. Titulo com tipo inválido

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": 123, "autor": "J. R. R. Tolkien", "ano": 1954, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"Corpo inválido. Envie um objeto JSON com titulo, autor, ano inteiro e genero nos tipos corretos."}
```

Resultado: APROVADO.

## 22. Tipo de conteúdo não suportado

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: text/plain

{"titulo": "O Senhor dos Anéis", "autor": "J. R. R. Tolkien", "ano": 1954, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 415
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"Tipo de conteúdo não suportado. Use application/json."}
```

Resultado: APROVADO.

## 23. Id não numérico

```http
DELETE /livros/abc HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"O id deve ser um número inteiro válido."}
```

Resultado: APROVADO.

## 24. Corpo ausente

```http
POST /livros HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"Corpo inválido. Envie um objeto JSON com titulo, autor, ano inteiro e genero nos tipos corretos."}
```

Resultado: APROVADO.

## 25. Corpo nulo

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

null
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"Corpo inválido. Envie um objeto JSON com titulo, autor, ano inteiro e genero nos tipos corretos."}
```

Resultado: APROVADO.

## 26. Texto vazio

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "O Senhor dos Anéis", "autor": "J. R. R. Tolkien", "ano": 1954, "genero": ""}
```

Resposta real:

```http
HTTP/1.1 400
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"O campo genero é obrigatório e não pode ficar em branco."}
```

Resultado: APROVADO.

## 27. Espaços removidos e id gerado pelo banco

```http
POST /livros HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"id": 9999, "titulo": "  O Senhor dos Anéis  ", "autor": "  J. R. R. Tolkien  ", "ano": 1954, "genero": "  Fantasia  "}
```

Resposta real:

```http
HTTP/1.1 201
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia","id":33}
```

Resultado: APROVADO.

## 28. Limpeza do livro usado no teste de espaços

```http
DELETE /livros/33 HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 43
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"mensagem":"Livro excluído com sucesso."}
```

Resultado: APROVADO.

## 29. Requisições inválidas não alteram os registros

```http
GET /livros HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 339
Date: Thu, 26 Nov 2026 18:46:23 GMT
Connection: close

{"quantidade":3,"livros":[{"titulo":"Harry Potter e a Pedra Filosofal","autor":"J. K. Rowling","ano":1997,"genero":"Fantasia","id":1},{"titulo":"O Hobbit: edição revisada","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia","id":2},{"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia","id":4}]}
```

Resultado: APROVADO.

## 30. Falha real de persistência retorna 500 genérico

```http
POST /livros?trace=true HTTP/1.1
Host: localhost:8080
Content-Type: application/json; charset=utf-8

{"titulo": "Teste de falha de persistência", "autor": "J. R. R. Tolkien", "ano": 1800, "genero": "Fantasia"}
```

Resposta real:

```http
HTTP/1.1 500
Content-Type: application/json
Transfer-Encoding: chunked
Date: Thu, 26 Nov 2026 18:46:50 GMT
Connection: close

{"mensagem":"Não foi possível concluir a operação. Tente novamente mais tarde."}
```

Resultado: APROVADO.

## 31. Falha de persistência não cria registro

```http
GET /livros HTTP/1.1
Host: localhost:8080
```

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 339
Date: Thu, 26 Nov 2026 18:46:50 GMT
Connection: close

{"quantidade":3,"livros":[{"titulo":"Harry Potter e a Pedra Filosofal","autor":"J. K. Rowling","ano":1997,"genero":"Fantasia","id":1},{"titulo":"O Hobbit: edição revisada","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia","id":2},{"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia","id":4}]}
```

Resultado: APROVADO.
