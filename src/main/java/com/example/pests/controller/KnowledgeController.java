package com.example.pests.controller;

import com.example.pests.dto.PestDetailDTO;
import com.example.pests.entity.Pest;
import com.example.pests.exception.ResourceNotFoundException;
import com.example.pests.service.KnowledgeService;
import com.example.pests.util.ApiResponse;
import com.example.pests.repository.PestRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/knowledge")
public class KnowledgeController {

    private final KnowledgeService knowledgeService;
    private final PestRepository pestRepository;

    @Autowired
    public KnowledgeController(KnowledgeService knowledgeService, PestRepository pestRepository) {
        this.knowledgeService = knowledgeService;
        this.pestRepository = pestRepository;
    }

    @GetMapping("/tree")
    public ApiResponse<List<Map<String, Object>>> getTaxonomyTree() {
        List<Map<String, Object>> tree = knowledgeService.getTaxonomyTree();
        return ApiResponse.success(tree);
    }

    @GetMapping("/detail/{speciesId}")
    public ApiResponse<PestDetailDTO> getPestDetail(@PathVariable Long speciesId) {
        PestDetailDTO pestDetail = knowledgeService.getPestDetail(speciesId);
        return ApiResponse.success(pestDetail);
    }

    @GetMapping("/search")
    public ApiResponse<List<Long>> searchPest(@RequestParam String keyword) {
        List<Long> speciesIds = knowledgeService.findSpeciesIdByPestName(keyword);
        if (speciesIds != null && !speciesIds.isEmpty()) {
            return ApiResponse.success(speciesIds);
        } else {
            throw new ResourceNotFoundException("未找到匹配的害虫");
        }
    }
}
