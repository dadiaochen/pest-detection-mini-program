// KnowledgeService.java
package com.example.pests.service;

import com.example.pests.dto.PestDetailDTO;

import java.util.List;
import java.util.Map;

public interface KnowledgeService {
    PestDetailDTO getPestDetail(Long speciesId);
    List<Map<String, Object>> getTaxonomyTree();
    List<Long> findSpeciesIdByPestName(String pestName);
}