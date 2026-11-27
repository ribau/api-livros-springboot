package br.com.viniciusribau.apilivros.repository;

import br.com.viniciusribau.apilivros.model.Livro;
import org.springframework.data.jpa.repository.JpaRepository;

public interface LivroRepository extends JpaRepository<Livro, Long> {
}
