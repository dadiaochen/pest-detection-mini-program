package com.example.pests.service;

import com.example.pests.dto.TaxonomyNodeDTO;
import com.example.pests.entity.Taxonomy;
import java.util.List;
import java.util.Map;

public interface TaxonomyService {
    void buildTree(List<Taxonomy> nodes);
    List<TaxonomyNodeDTO> getTaxonomyTree();
    List<Map<String, Object>> getFormattedTaxonomyTree(); // 新增
    Taxonomy saveTaxonomy(Taxonomy taxonomy);
    Taxonomy updateTaxonomy(Long id, Taxonomy taxonomy);
    void deleteTaxonomy(Long id);
}
