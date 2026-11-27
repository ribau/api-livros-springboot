"""Executa os testes HTTP reais em um banco H2 isolado, sem dependências Python externas."""

import json
import os
from pathlib import Path
import platform
import shutil
import socket
import subprocess
import time
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4
from zipfile import ZipFile


RAIZ = Path(__file__).resolve().parents[3]
JAR = RAIZ / "target/api-livros-0.0.1-SNAPSHOT.jar"
JAVA = str(Path(os.environ["JAVA_HOME"]) / "bin/java") if os.environ.get("JAVA_HOME") else shutil.which("java")
PASTA = RAIZ / "target" / ("verificacao-" + uuid4().hex[:8])
EVIDENCIA = RAIZ / "docs/evidencias/testes-http.md"
URL = "http://localhost:8080"
CLIENTE = build_opener(ProxyHandler({}))
registros = []
processo = None
arquivos_log = []


def requisitar(metodo, caminho, corpo=None, tipo_conteudo="application/json; charset=utf-8"):
    texto = json.dumps(corpo, ensure_ascii=False) if isinstance(corpo, dict) else corpo
    dados = texto.encode("utf-8") if texto is not None else None
    pedido = Request(URL + caminho, data=dados, method=metodo, headers={"Accept": "application/json"})
    if dados is not None:
        pedido.add_header("Content-Type", tipo_conteudo)
    try:
        resposta = CLIENTE.open(pedido, timeout=10)
    except HTTPError as erro:
        resposta = erro
    with resposta:
        bruto = resposta.read().decode("utf-8")
        return resposta.code, dict(resposta.headers), bruto, texto


def testar(nome, metodo, caminho, esperado, corpo=None, validar=lambda dados: True,
           tipo_conteudo="application/json; charset=utf-8"):
    status, cabecalhos, bruto, enviado = requisitar(metodo, caminho, corpo, tipo_conteudo)
    registro = [f"## {len(registros) + 1}. {nome}", "", "```http", f"{metodo} {caminho} HTTP/1.1", "Host: localhost:8080"]
    if enviado is not None:
        registro += [f"Content-Type: {tipo_conteudo}", "", enviado]
    registro += ["```", "", "Resposta real:", "", "```http", f"HTTP/1.1 {status}"]
    registro += [f"{chave}: {valor}" for chave, valor in cabecalhos.items()]
    registro += ["", bruto, "```", ""]
    registros.append(registro)
    dados = json.loads(bruto)
    try:
        assert status == esperado, f"Status esperado: {esperado}; recebido: {status}."
        assert validar(dados), "O corpo da resposta não atende ao resultado esperado."
    except AssertionError as erro:
        registro += [f"Resultado: REPROVADO. {erro}", ""]
        raise
    registro += ["Resultado: APROVADO.", ""]
    print(f"APROVADO: {nome} ({status})", flush=True)
    return dados


def iniciar(numero):
    global processo
    log = (PASTA / f"servidor-{numero}.log").open("w", encoding="utf-8")
    arquivos_log.append(log)
    processo = subprocess.Popen(
        [JAVA, "-Dfile.encoding=UTF-8", "-jar", str(JAR),
         "--spring.datasource.url=jdbc:h2:file:./" + (PASTA / "banco/livros").relative_to(RAIZ).as_posix()],
        cwd=RAIZ, stdout=log, stderr=subprocess.STDOUT,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    for _ in range(180):
        if processo.poll() is not None:
            raise RuntimeError(f"O servidor encerrou durante a inicialização. Consulte {log.name}.")
        try:
            carga_concluida = "Carga inicial verificada." in Path(log.name).read_text(encoding="utf-8", errors="replace")
            if carga_concluida and requisitar("GET", "/livros")[0] == 200:
                return
        except (URLError, OSError):
            pass
        time.sleep(0.5)
    raise RuntimeError("O servidor não ficou disponível em 90 segundos.")


def parar():
    global processo
    if processo is not None and processo.poll() is None:
        # Aguarda a gravação do H2 antes de encerrar o processo de teste no Windows.
        time.sleep(1)
        processo.terminate()
        try:
            processo.wait(timeout=15)
        except subprocess.TimeoutExpired:
            processo.kill()
            processo.wait(timeout=5)
    processo = None
    for arquivo in arquivos_log:
        if not arquivo.closed:
            arquivo.close()


def preparar_falha_controlada():
    # A restrição existe somente no banco isolado de teste, nunca em ./data/livros.
    with ZipFile(JAR) as pacote:
        nome = next(nome for nome in pacote.namelist() if nome.startswith("BOOT-INF/lib/h2-") and nome.endswith(".jar"))
        h2 = PASTA / Path(nome).name
        h2.write_bytes(pacote.read(nome))
    retorno = subprocess.run(
        [JAVA, "-cp", str(h2), "org.h2.tools.Shell", "-url",
         "jdbc:h2:file:./" + (PASTA / "banco/livros").relative_to(RAIZ).as_posix(),
         "-user", "sa", "-password", "", "-sql",
         "ALTER TABLE livro ADD CONSTRAINT falha_controlada CHECK (ano <> 1800)"],
        cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    )
    if "Exception" in retorno.stdout or "Error" in retorno.stdout:
        raise RuntimeError("Não foi possível preparar a falha controlada: " + retorno.stdout)


def executar():
    with socket.socket() as conexao:
        if conexao.connect_ex(("127.0.0.1", 8080)) == 0:
            raise RuntimeError("A porta 8080 está ocupada. Encerre a aplicação antes dos testes.")
    if not JAVA or not JAR.is_file():
        raise RuntimeError("Configure o JDK 25 e execute o Maven Wrapper com package antes dos testes.")
    PASTA.mkdir(parents=True)
    (PASTA / "banco").mkdir()
    inicial = [
        {"id": 1, "titulo": "Harry Potter e a Pedra Filosofal", "autor": "J. K. Rowling", "ano": 1997, "genero": "Fantasia"},
        {"id": 2, "titulo": "O Hobbit", "autor": "J. R. R. Tolkien", "ano": 1937, "genero": "Fantasia"},
        {"id": 3, "titulo": "Dom Casmurro", "autor": "Machado de Assis", "ano": 1899, "genero": "Romance"},
    ]
    novo = {"titulo": "O Senhor dos Anéis", "autor": "J. R. R. Tolkien", "ano": 1954, "genero": "Fantasia"}
    atualizado = {"titulo": "O Hobbit: edição revisada", "autor": "J. R. R. Tolkien", "ano": 1937, "genero": "Fantasia"}
    iniciar(1)
    testar("GET com os três livros iniciais e quantidade", "GET", "/livros", 200,
           validar=lambda d: d == {"quantidade": 3, "livros": inicial})
    criado = testar("POST cria um livro", "POST", "/livros", 201, novo,
                    lambda d: d == {"id": 4, **novo})
    testar("GET contém o livro criado", "GET", "/livros", 200,
           validar=lambda d: d == {"quantidade": 4, "livros": inicial + [criado]})
    alterado = testar("PUT atualiza o livro 2", "PUT", "/livros/2", 200, atualizado,
                      lambda d: d == {"id": 2, **atualizado})
    esperado = [inicial[0], alterado, inicial[2], criado]
    testar("GET confirma a atualização", "GET", "/livros", 200,
           validar=lambda d: d == {"quantidade": 4, "livros": esperado})
    testar("DELETE exclui o livro 3 com confirmação", "DELETE", "/livros/3", 200,
           validar=lambda d: d == {"mensagem": "Livro excluído com sucesso."})
    esperado = [inicial[0], alterado, criado]
    apos_exclusao = testar("GET confirma a exclusão", "GET", "/livros", 200,
                           validar=lambda d: d == {"quantidade": 3, "livros": esperado})
    testar("PUT em id inexistente", "PUT", "/livros/9999", 404, atualizado,
           lambda d: d == {"mensagem": "Livro não encontrado."})
    testar("DELETE em id inexistente", "DELETE", "/livros/9999", 404,
           validar=lambda d: d == {"mensagem": "Livro não encontrado."})
    testar("POST sem titulo obrigatório", "POST", "/livros", 400,
           {"autor": "Autor de teste", "ano": 2020, "genero": "Romance"},
           lambda d: "titulo" in d.get("mensagem", ""))

    parar()
    iniciar(2)
    testar("Reinicialização preserva os registros sem duplicar a carga inicial", "GET", "/livros", 200,
           validar=lambda d: d == apos_exclusao)
    erro = lambda d: set(d) == {"mensagem"} and bool(d["mensagem"])
    testar("JSON malformado", "POST", "/livros", 400, '{"titulo":', erro)
    testar("PUT sem todos os campos obrigatórios", "PUT", "/livros/2", 400, {"titulo": "Incompleto"}, erro)
    testar("Texto composto somente de espaços", "POST", "/livros", 400, {**novo, "titulo": "   "}, erro)
    testar("Campo obrigatório nulo", "POST", "/livros", 400, {**novo, "autor": None}, erro)
    testar("Ano zero", "POST", "/livros", 400, {**novo, "ano": 0}, erro)
    testar("Ano negativo", "POST", "/livros", 400, {**novo, "ano": -1}, erro)
    testar("Ano futuro", "POST", "/livros", 400, {**novo, "ano": datetime.now().year + 1}, erro)
    testar("Ano fracionário", "POST", "/livros", 400, {**novo, "ano": 1997.5}, erro)
    testar("Ano com tipo inválido", "POST", "/livros", 400, {**novo, "ano": "1997"}, erro)
    testar("Titulo com tipo inválido", "POST", "/livros", 400, {**novo, "titulo": 123}, erro)
    testar("Tipo de conteúdo não suportado", "POST", "/livros", 415, novo, erro, "text/plain")
    testar("Id não numérico", "DELETE", "/livros/abc", 400, validar=erro)
    testar("Corpo ausente", "POST", "/livros", 400, validar=erro)
    testar("Corpo nulo", "POST", "/livros", 400, "null", erro)
    testar("Texto vazio", "POST", "/livros", 400, {**novo, "genero": ""}, erro)
    normalizado = testar("Espaços removidos e id gerado pelo banco", "POST", "/livros", 201,
                        {"id": 9999, **novo, "titulo": "  O Senhor dos Anéis  ", "autor": "  J. R. R. Tolkien  ", "genero": "  Fantasia  "},
                        lambda d: isinstance(d.get("id"), int) and d["id"] > 4 and d["id"] != 9999
                        and {chave: valor for chave, valor in d.items() if chave != "id"} == novo)
    testar("Limpeza do livro usado no teste de espaços", "DELETE", f"/livros/{normalizado['id']}", 200,
           validar=lambda d: d == {"mensagem": "Livro excluído com sucesso."})
    testar("Requisições inválidas não alteram os registros", "GET", "/livros", 200,
           validar=lambda d: d == apos_exclusao)

    parar()
    preparar_falha_controlada()
    iniciar(3)
    testar("Falha real de persistência retorna 500 genérico", "POST", "/livros?trace=true", 500,
           {**novo, "titulo": "Teste de falha de persistência", "ano": 1800},
           lambda d: d == {"mensagem": "Não foi possível concluir a operação. Tente novamente mais tarde."})
    testar("Falha de persistência não cria registro", "GET", "/livros", 200,
           validar=lambda d: d == apos_exclusao)
    parar()
    log = (PASTA / "servidor-3.log").read_text(encoding="utf-8", errors="replace")
    assert "Falha interna ao processar" in log and "falha_controlada" in log.lower(), "O detalhe da falha deve constar apenas no log do servidor."


if __name__ == "__main__":
    sucesso = False
    try:
        executar()
        sucesso = True
    finally:
        parar()
        if registros:
            data = datetime.now(timezone(timedelta(hours=-3))).isoformat(timespec="seconds")
            versao_java = subprocess.run([JAVA, "-version"], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
            resumo = ["# Evidências reais dos testes HTTP", "", f"Execução: {data} (America/Fortaleza).", "",
                      f"Ambiente: {platform.system()} {platform.release()}; Python {platform.python_version()}; Spring Boot 4.2.0; porta 8080.", "",
                      "Versão real do Java:", "", "```text", (versao_java.stderr or versao_java.stdout).strip(), "```", "",
                      "Cliente: Python, biblioteca padrão urllib. Os corpos e cabeçalhos abaixo foram capturados das respostas HTTP reais.", "",
                      "Banco H2 em arquivo novo e exclusivo em target/verificacao-*/banco/livros. O banco ./data/livros não é alterado.", "",
                      "Os itens 1 a 10 são os testes obrigatórios. O item 11 compara todos os dados após encerrar e iniciar outro processo Java.", "",
                      "Para provocar a falha de persistência, somente o banco de teste recebeu CHECK (ano <> 1800) via H2 Shell, com o servidor parado. A resposta 500 e o detalhe no log foram verificados.", "",
                      f"Resultado geral: {'APROVADO' if sucesso else 'REPROVADO'}; {len(registros)} requisições registradas.", ""]
            for registro in registros:
                resumo.extend(registro)
            EVIDENCIA.parent.mkdir(parents=True, exist_ok=True)
            EVIDENCIA.write_text("\n".join(resumo), encoding="utf-8")
        if sucesso:
            print(f"Evidências salvas em {EVIDENCIA.relative_to(RAIZ)}", flush=True)
