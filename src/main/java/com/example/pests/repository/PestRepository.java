package com.example.pests.repository;

import com.example.pests.entity.Pest;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface PestRepository extends JpaRepository<Pest, Long> {
    @Query("SELECT p FROM Pest p WHERE " +
            "LOWER(p.name) LIKE LOWER(CONCAT('%', :keyword, '%')) OR " +
            "LOWER(p.scientificName) LIKE LOWER(CONCAT('%', :keyword, '%'))")
    List<Pest> searchByKeyword(@Param("keyword") String keyword);

    Optional<Pest> findByNameContainingIgnoreCase(String name);

    // 添加新方法
    @Query("SELECT p.species.id FROM Pest p WHERE LOWER(p.name) LIKE LOWER(CONCAT('%', :name, '%')) OR LOWER(p.scientificName) LIKE LOWER(CONCAT('%', :name, '%'))")
    Optional<Long> findSpeciesIdByNameOrScientificName(@Param("name") String name);

    Optional<Pest> findBySpeciesId(Long speciesId);
}

