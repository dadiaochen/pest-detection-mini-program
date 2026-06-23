package com.example.pests.repository;

import com.example.pests.entity.Taxonomy;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;

public interface TaxonomyRepository extends JpaRepository<Taxonomy, Long> {

    @Query("SELECT t FROM Taxonomy t WHERE t.parent IS NULL")
    List<Taxonomy> findRootNodes();

    @Query("SELECT t FROM Taxonomy t WHERE t.parent.id = :parentId")
    List<Taxonomy> findByParentId(Long parentId);
}