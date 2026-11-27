# Execução real pelo Maven Wrapper

Comando: `mvnw.cmd spring-boot:run`.

Configuração original: porta 8080 e banco `jdbc:h2:file:./data/livros`.

Resposta real:

```http
HTTP/1.1 200
Content-Type: application/json
Content-Length: 312
Date: Thu, 26 Nov 2026 18:44:45 GMT
Connection: close

{"quantidade":3,"livros":[{"titulo":"Harry Potter e a Pedra Filosofal","autor":"J. K. Rowling","ano":1997,"genero":"Fantasia","id":1},{"titulo":"O Hobbit","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia","id":2},{"titulo":"Dom Casmurro","autor":"Machado de Assis","ano":1899,"genero":"Romance","id":3}]}
```

Resultado: APROVADO.

Verificação executada no Windows. O script `mvnw` para Linux/macOS foi mantido; não foi executado nesses sistemas.
