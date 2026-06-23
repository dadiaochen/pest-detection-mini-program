package com.example.pests.controller;

import com.example.pests.dto.TaxonomyNodeDTO;
import com.example.pests.entity.Taxonomy;
import com.example.pests.service.TaxonomyService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/taxonomy")
public class TaxonomyController {
    @Autowired
    private TaxonomyService taxonomyService;

    @GetMapping
    public List<TaxonomyNodeDTO> getTaxonomyTree() {
        return taxonomyService.getTaxonomyTree();
    }

    // 新增：专门为前端提供分类树的方法
    @GetMapping("/tree")
    public List<Map<String, Object>> getFormattedTaxonomyTree() {
        return taxonomyService.getFormattedTaxonomyTree();
    }

    @PostMapping
    @PreAuthorize("hasRole('ADMIN')")
    public Taxonomy createTaxonomy(@RequestBody Taxonomy taxonomy) {
        return taxonomyService.saveTaxonomy(taxonomy);
    }

    @PutMapping("/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    public Taxonomy updateTaxonomy(@PathVariable Long id, @RequestBody Taxonomy taxonomy) {
        return taxonomyService.updateTaxonomy(id, taxonomy);
    }

    @DeleteMapping("/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    public void deleteTaxonomy(@PathVariable Long id) {
        taxonomyService.deleteTaxonomy(id);
    }
}
