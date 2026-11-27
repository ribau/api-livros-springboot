package br.com.viniciusribau.apilivros.controller;

import java.time.Year;
import java.util.LinkedHashMap;
import java.util.Map;

import br.com.viniciusribau.apilivros.model.Livro;
import br.com.viniciusribau.apilivros.repository.LivroRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.HttpMediaTypeNotSupportedException;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/livros")
public class LivroController {

    private static final Logger LOGGER = LoggerFactory.getLogger(LivroController.class);

    private final LivroRepository repository;

    public LivroController(LivroRepository repository) {
        this.repository = repository;
    }

    @GetMapping
    public Map<String, Object> listar() {
        var livros = repository.findAll(Sort.by("id"));
        Map<String, Object> resposta = new LinkedHashMap<>();
        resposta.put("quantidade", livros.size());
        resposta.put("livros", livros);
        return resposta;
    }

    @PostMapping
    public ResponseEntity<Livro> criar(@RequestBody Livro livro) {
        validarENormalizar(livro);
        return ResponseEntity.status(HttpStatus.CREATED).body(repository.save(livro));
    }

    @PutMapping("/{id}")
    public Livro atualizar(@PathVariable Long id, @RequestBody Livro livro) {
        validarENormalizar(livro);
        Livro existente = buscar(id);
        existente.setTitulo(livro.getTitulo());
        existente.setAutor(livro.getAutor());
        existente.setAno(livro.getAno());
        existente.setGenero(livro.getGenero());
        return repository.save(existente);
    }

    @DeleteMapping("/{id}")
    public Map<String, String> excluir(@PathVariable Long id) {
        repository.delete(buscar(id));
        return Map.of("mensagem", "Livro excluído com sucesso.");
    }

    private Livro buscar(Long id) {
        return repository.findById(id).orElseThrow(() ->
                new ResponseStatusException(HttpStatus.NOT_FOUND, "Livro não encontrado."));
    }

    private void validarENormalizar(Livro livro) {
        livro.setTitulo(validarTexto(livro.getTitulo(), "titulo"));
        livro.setAutor(validarTexto(livro.getAutor(), "autor"));
        livro.setGenero(validarTexto(livro.getGenero(), "genero"));

        if (livro.getAno() == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "O campo ano é obrigatório.");
        }
        if (livro.getAno() <= 0 || livro.getAno() > Year.now().getValue()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                    "O campo ano deve ser maior que zero e não pode ser futuro.");
        }
    }

    private String validarTexto(String valor, String campo) {
        if (valor == null || valor.isBlank()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                    "O campo " + campo + " é obrigatório e não pode ficar em branco.");
        }
        return valor.strip();
    }

    @ExceptionHandler(ResponseStatusException.class)
    public ResponseEntity<Map<String, String>> tratarStatus(ResponseStatusException exception) {
        return ResponseEntity.status(exception.getStatusCode())
                .body(Map.of("mensagem", exception.getReason()));
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    public ResponseEntity<Map<String, String>> tratarCorpoInvalido() {
        return ResponseEntity.badRequest().body(Map.of("mensagem",
                "Corpo inválido. Envie um objeto JSON com titulo, autor, ano inteiro e genero nos tipos corretos."));
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    public ResponseEntity<Map<String, String>> tratarIdInvalido() {
        return ResponseEntity.badRequest()
                .body(Map.of("mensagem", "O id deve ser um número inteiro válido."));
    }

    @ExceptionHandler(HttpMediaTypeNotSupportedException.class)
    public ResponseEntity<Map<String, String>> tratarTipoDeConteudoInvalido() {
        return ResponseEntity.status(HttpStatus.UNSUPPORTED_MEDIA_TYPE)
                .body(Map.of("mensagem", "Tipo de conteúdo não suportado. Use application/json."));
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<Map<String, String>> tratarErroInterno(Exception exception) {
        LOGGER.error("Falha interna ao processar a operação de livros.", exception);
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(Map.of("mensagem", "Não foi possível concluir a operação. Tente novamente mais tarde."));
    }
}
