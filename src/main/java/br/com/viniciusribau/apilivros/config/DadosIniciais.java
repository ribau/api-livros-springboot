package br.com.viniciusribau.apilivros.config;

import java.util.List;

import br.com.viniciusribau.apilivros.model.Livro;
import br.com.viniciusribau.apilivros.repository.LivroRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
public class DadosIniciais implements CommandLineRunner {

    private static final Logger LOGGER = LoggerFactory.getLogger(DadosIniciais.class);

    private final LivroRepository repository;

    public DadosIniciais(LivroRepository repository) {
        this.repository = repository;
    }

    @Override
    public void run(String... args) {
        if (repository.count() == 0) {
            repository.saveAll(List.of(
                    new Livro("Harry Potter e a Pedra Filosofal", "J. K. Rowling", 1997, "Fantasia"),
                    new Livro("O Hobbit", "J. R. R. Tolkien", 1937, "Fantasia"),
                    new Livro("Dom Casmurro", "Machado de Assis", 1899, "Romance")
            ));
        }
        LOGGER.info("Carga inicial verificada.");
    }
}
