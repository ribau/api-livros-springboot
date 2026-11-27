## Identificação
- **Instituição:** UNINASSAU
- **Disciplina:** Backend Frameworks
- **Atividade:** AV2 - Revisão 2/2
- **Aluno:** Vinicius Ribau
- **Matrícula:** 01794959

## Objetivo

Implementar uma API REST para cadastrar, listar, atualizar e excluir livros, com persistência por JPA em banco H2. Projeto da atividade AV2, com as quatro rotas solicitadas e validação manual.

## Tecnologias e versões

| Tecnologia | Versão utilizada |
| --- | --- |
| Java | 25 (testado com Eclipse Temurin 25.0.5.1+2) |
| Spring Boot | 4.2.0 |
| Maven | 3.10.2, obtido pelo Maven Wrapper |
| Maven Wrapper | 3.3.4 |
| Spring Data JPA | 4.2.0 |
| Hibernate ORM | 7.4.15.Final |
| H2 Database | 2.5.252 |

O [Spring Boot 4.2.0 suporta Java 25](https://docs.spring.io/spring-boot/4.2/system-requirements.html). O computador de desenvolvimento tinha Java 17; os testes foram executados com um JDK 25 portátil, sem alterar o Java do sistema. A compilação usa `java.version=25` no `pom.xml`.

## Criação no Spring Initializr e dependências

O projeto foi gerado pelo [Spring Initializr](https://start.spring.io/) com as seguintes opções:

| Opção | Valor |
| --- | --- |
| Project | Maven |
| Language | Java |
| Spring Boot | 4.2.0 |
| Group | `br.com.viniciusribau` |
| Artifact / Name | `api-livros` |
| Package name | `br.com.viniciusribau.apilivros` |
| Packaging | Jar |
| Java | 25 |
| Dependencies | Spring Web, Spring Data JPA, H2 Database |

O identificador `4.2.0.RELEASE` apresentado nos metadados do Initializr foi ajustado no `pom.xml` para `4.2.0`, versão publicada no Maven Central. No Spring Boot 4, Spring Web usa o artefato `spring-boot-starter-webmvc`. As outras dependências diretas são `spring-boot-starter-data-jpa` e `h2` com escopo `runtime`.

Os complementos de console H2 e de testes gerados automaticamente pelo Initializr foram removidos. Os testes HTTP usam a biblioteca padrão do Python; nenhuma dependência adicional foi acrescentada ao Maven.

## Pré-requisitos

- JDK 25, com `JAVA_HOME` apontando para sua instalação.
- Acesso à internet na primeira execução, para baixar o Maven e as dependências.
- Porta 8080 disponível e permissão de escrita na pasta do projeto.
- Git para clonar o repositório.
- Python 3.9 ou superior somente para reproduzir os testes HTTP automatizados.

Não é necessário instalar Maven separadamente.

## Instruções de execução

Repositório público: [ribau/api-livros-springboot](https://github.com/ribau/api-livros-springboot).

```text
git clone https://github.com/ribau/api-livros-springboot.git
cd api-livros-springboot
```

### Windows / PowerShell

Na pasta que contém `pom.xml`:

```powershell
java -version
.\mvnw.cmd spring-boot:run
```

Para selecionar um JDK 25 já instalado, ajuste o caminho à sua máquina:

```powershell
$env:JAVA_HOME = 'C:\caminho\para\jdk-25'
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
.\mvnw.cmd spring-boot:run
```

No ambiente local desta entrega, o JDK portátil está fora do repositório. A partir de `api-livros/`, ele pode ser selecionado assim:

```powershell
$env:JAVA_HOME = (Resolve-Path '..\.tools\jdk25\jdk-25.0.5.1+2').Path
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
.\mvnw.cmd spring-boot:run
```

### Linux / macOS

Com o JDK 25 configurado e na pasta que contém `pom.xml`:

```bash
java -version
./mvnw spring-boot:run
```

Endereço: `http://localhost:8080`. Aguarde a mensagem `Carga inicial verificada.` antes das requisições. Para encerrar, pressione `Ctrl+C`.

Para gerar o JAR:

```powershell
.\mvnw.cmd clean verify
java -jar target/api-livros-0.0.1-SNAPSHOT.jar
```

No Linux/macOS, use `./mvnw clean verify` e o mesmo comando `java -jar`.

## Configuração do banco

A configuração está em [application.properties](src/main/resources/application.properties):

```properties
server.port=8080
spring.datasource.url=jdbc:h2:file:./data/livros
spring.datasource.username=sa
spring.datasource.password=
spring.jpa.hibernate.ddl-auto=update
spring.jpa.open-in-view=false
```

O banco usa arquivo, mantendo os dados após reiniciar. O caminho é relativo à pasta de execução; inicie sempre pela raiz do projeto. A tabela `livro` é criada pelo mapeamento da entidade JPA. Os campos obrigatórios têm `nullable=false`; os textos usam `@Lob` para evitar o limite padrão de 255 caracteres. O `id` é `Long`, com `@Id` e `@GeneratedValue(strategy = IDENTITY)`.

A pasta `data/` e os arquivos H2 são ignorados pelo Git. Cada clone começa sem banco e recebe a carga inicial na primeira execução. O console H2 está desabilitado.

O `CommandLineRunner` em [DadosIniciais.java](src/main/java/br/com/viniciusribau/apilivros/config/DadosIniciais.java) verifica `repository.count() == 0` antes de inserir:

| titulo | autor | ano | genero |
| --- | --- | --- | --- |
| Harry Potter e a Pedra Filosofal | J. K. Rowling | 1997 | Fantasia |
| O Hobbit | J. R. R. Tolkien | 1937 | Fantasia |
| Dom Casmurro | Machado de Assis | 1899 | Romance |

Se houver qualquer registro, a carga não é repetida. Se todos os livros forem excluídos e a aplicação reiniciar, a tabela estará vazia e os três livros serão inseridos novamente. IDs são gerados pelo banco e podem ter lacunas após exclusões, falhas ou reinícios.

## Rotas

| Método e rota | Comportamento | Resposta |
| --- | --- | --- |
| `GET /livros` | Consulta o banco, ordenando por `id` | 200, com `quantidade` e `livros` |
| `POST /livros` | Valida e persiste um livro | 201, com o livro criado |
| `PUT /livros/{id}` | Substitui os quatro campos do livro existente | 200 com o livro atualizado; 404 se não existir |
| `DELETE /livros/{id}` | Exclui o livro existente | 200 com confirmação JSON; 404 se não existir |

POST e PUT exigem `titulo`, `autor`, `ano` e `genero`. Os textos devem ser strings não vazias nem compostas somente de espaços; espaços nas extremidades são removidos. Não foi definido um limite de tamanho pela aplicação. O ano deve ser um número inteiro positivo e não pode ultrapassar o ano corrente do servidor.

O PUT exige todos os quatro campos. O `id` enviado no corpo é ignorado: no POST, o banco gera o identificador; no PUT, vale o `id` da URL. Campos desconhecidos e tipos incompatíveis retornam 400.

Dados inválidos, JSON malformado, corpo ausente e ID que não pode ser interpretado como `Long` retornam 400. Tipo de conteúdo não suportado retorna 415, indicando o uso de `application/json`. Falhas internas, incluindo falhas de persistência, retornam 500 com mensagem genérica. Os detalhes e a exceção são registrados apenas no log do servidor; a resposta não contém stack trace.

## Exemplos de requisições e respostas

Estes exemplos correspondem às execuções reais documentadas em [testes-http.md](docs/evidencias/testes-http.md). A ordem das propriedades JSON não altera seu significado.

### GET /livros — 200

```http
GET http://localhost:8080/livros
```

```json
{
  "quantidade": 3,
  "livros": [
    {"id": 1, "titulo": "Harry Potter e a Pedra Filosofal", "autor": "J. K. Rowling", "ano": 1997, "genero": "Fantasia"},
    {"id": 2, "titulo": "O Hobbit", "autor": "J. R. R. Tolkien", "ano": 1937, "genero": "Fantasia"},
    {"id": 3, "titulo": "Dom Casmurro", "autor": "Machado de Assis", "ano": 1899, "genero": "Romance"}
  ]
}
```

### POST /livros — 201

```http
POST http://localhost:8080/livros
Content-Type: application/json

{"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia"}
```

```json
{"id":4,"titulo":"O Senhor dos Anéis","autor":"J. R. R. Tolkien","ano":1954,"genero":"Fantasia"}
```

### PUT /livros/2 — 200

```http
PUT http://localhost:8080/livros/2
Content-Type: application/json

{"titulo":"O Hobbit: edição revisada","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia"}
```

```json
{"id":2,"titulo":"O Hobbit: edição revisada","autor":"J. R. R. Tolkien","ano":1937,"genero":"Fantasia"}
```

### DELETE /livros/3 — 200

```http
DELETE http://localhost:8080/livros/3
```

```json
{"mensagem":"Livro excluído com sucesso."}
```

### Livro inexistente — 404

```http
DELETE http://localhost:8080/livros/9999
```

```json
{"mensagem":"Livro não encontrado."}
```

A mesma mensagem e status são retornados por PUT para um ID inexistente, com corpo válido.

### POST sem campo obrigatório — 400

```http
POST http://localhost:8080/livros
Content-Type: application/json

{"autor":"Autor de teste","ano":2020,"genero":"Romance"}
```

```json
{"mensagem":"O campo titulo é obrigatório e não pode ficar em branco."}
```

### Falha de persistência — 500

Resposta observada no teste de falha controlada do banco isolado:

```json
{"mensagem":"Não foi possível concluir a operação. Tente novamente mais tarde."}
```

## Evidências e reprodução dos testes

As 31 verificações HTTP passaram. As requisições, os cabeçalhos, os corpos recebidos e o resultado de cada verificação estão em [docs/evidencias/testes-http.md](docs/evidencias/testes-http.md). Os itens 1 a 10 seguem a ordem exigida pelo enunciado. O item 11 comprova que um novo processo Java preserva exatamente os dados, sem duplicar a carga inicial.

O resultado da compilação está em [compilacao.txt](docs/evidencias/compilacao.txt), e a inicialização pela configuração original está em [execucao-wrapper.md](docs/evidencias/execucao-wrapper.md). A execução foi verificada no Windows; Linux/macOS não foram testados neste ambiente.

As verificações adicionais cobrem validação, JSON malformado, remoção de espaços, ID gerado pelo banco e falha real de persistência. Para provocar a falha, o script acrescenta uma restrição SQL somente ao banco isolado em `target/`; o banco normal não é alterado.

Com JDK 25 e Python configurados, encerre qualquer aplicação que ocupe a porta 8080 e execute na raiz do projeto:

```powershell
.\mvnw.cmd clean verify
python src/test/python/testar_api.py
```

No Linux/macOS:

```bash
./mvnw clean verify
python3 src/test/python/testar_api.py
```

O Maven compila e empacota; os testes HTTP são executados pelo comando Python separado. O script usa banco novo a cada execução, inicia e encerra os processos Java e atualiza o arquivo de evidências com respostas reais. Os logs locais ficam em `target/verificacao-*/`.

## Estrutura final

```text
api-livros/
├── .mvn/wrapper/maven-wrapper.properties
├── docs/evidencias/
│   ├── compilacao.txt
│   ├── execucao-wrapper.md
│   └── testes-http.md
├── src/
│   ├── main/
│   │   ├── java/br/com/viniciusribau/apilivros/
│   │   │   ├── ApiLivrosApplication.java
│   │   │   ├── config/DadosIniciais.java
│   │   │   ├── controller/LivroController.java
│   │   │   ├── model/Livro.java
│   │   │   └── repository/LivroRepository.java
│   │   └── resources/application.properties
│   └── test/python/testar_api.py
├── .gitattributes
├── .gitignore
├── mvnw
├── mvnw.cmd
├── pom.xml
└── README.md
```

## Checklist dos critérios de avaliação

| Critério | Valor | Onde é atendido |
| --- | --- | --- |
| Projeto Spring Boot/Maven organizado, executável e README claro | 1,0 | `pom.xml`, Maven Wrapper, `ApiLivrosApplication.java` e este README |
| Entidade JPA, repositório e banco configurados | 1,5 | `model/Livro.java`, `repository/LivroRepository.java`, `application.properties` |
| Carga inicial sem duplicação | 0,5 | `config/DadosIniciais.java`; evidências 1 e 11 |
| GET /livros com 3 livros e quantidade | 1,0 | `LivroController.listar`; evidência 1 |
| POST 201 | 1,5 | `LivroController.criar`; evidências 2 e 3 |
| PUT + 404 | 1,5 | `LivroController.atualizar`; evidências 4, 5 e 8 |
| DELETE + 404 | 1,5 | `LivroController.excluir`; evidências 6, 7 e 9 |
| Validação, erros e status coerentes | 1,0 | Validação e `@ExceptionHandler` em `LivroController`, configuração JSON; evidência 10 e testes adicionais |
| Testes evidenciados e repositório completo | 0,5 | `docs/evidencias/`, `src/test/python/testar_api.py` e repositório público com os arquivos do projeto |
