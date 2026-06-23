package com.example.pests.service.impl;

import com.example.pests.dto.TaxonomyNodeDTO;
import com.example.pests.entity.Taxonomy;
import com.example.pests.exception.ResourceNotFoundException;
import com.example.pests.repository.PestRepository;
import com.example.pests.repository.TaxonomyRepository;
import com.example.pests.service.TaxonomyService;
import org.springframework.stereotype.Service;

import java.util.*;

@Service
public class TaxonomyServiceImpl implements TaxonomyService {
    private final TaxonomyRepository taxonomyRepository;
    private final PestRepository pestRepository;

    public TaxonomyServiceImpl(TaxonomyRepository taxonomyRepository, PestRepository pestRepository) {
        this.taxonomyRepository = taxonomyRepository;
        this.pestRepository = pestRepository;
    }

    @Override
    public void buildTree(List<Taxonomy> nodes) {
        nodes.forEach(node -> {
            List<Taxonomy> children = taxonomyRepository.findByParentId(node.getId());
            node.setChildren(children);
            buildTree(children);
        });
    }

    public List<TaxonomyNodeDTO> getTaxonomyTree() {
        List<Taxonomy> rootNodes = taxonomyRepository.findRootNodes();
        return convertToNodeDTOList(rootNodes);
    }

    private List<TaxonomyNodeDTO> convertToNodeDTOList(List<Taxonomy> nodes) {
        List<TaxonomyNodeDTO> dtoList = new ArrayList<>();
        for (Taxonomy node : nodes) {
            TaxonomyNodeDTO dto = new TaxonomyNodeDTO();
            dto.setId(node.getId());
            dto.setName(node.getName());
            dto.setLevel(node.getLevel());
            List<Taxonomy> children = taxonomyRepository.findByParentId(node.getId());
            dto.setChildren(convertToNodeDTOList(children));
            dtoList.add(dto);
        }
        return dtoList;
    }

    @Override
    public List<Map<String, Object>> getFormattedTaxonomyTree() {
        List<Taxonomy> rootNodes = taxonomyRepository.findRootNodes();
        return formatTaxonomyTree(rootNodes);
    }

    private List<Map<String, Object>> formatTaxonomyTree(List<Taxonomy> nodes) {
        List<Map<String, Object>> result = new ArrayList<>();

        for (Taxonomy node : nodes) {
            Map<String, Object> nodeMap = new HashMap<>();
            nodeMap.put("id", node.getId());
            nodeMap.put("label", node.getName());
            nodeMap.put("level", node.getLevel());
            nodeMap.put("depth", node.getDepth());

            List<Taxonomy> children = taxonomyRepository.findByParentId(node.getId());
            if (!children.isEmpty()) {
                nodeMap.put("children", formatTaxonomyTree(children));
            } else {
                nodeMap.put("children", new ArrayList<>());
            }

            result.add(nodeMap);
        }

        return result;
    }

    @Override
    public Taxonomy saveTaxonomy(Taxonomy taxonomy) {
        System.out.println(taxonomy.getParent());
        return taxonomyRepository.save(taxonomy);
    }

    @Override
    public Taxonomy updateTaxonomy(Long id, Taxonomy taxonomy) {
        Taxonomy existingTaxonomy = taxonomyRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("分类不存在"));

        existingTaxonomy.setName(taxonomy.getName());
        existingTaxonomy.setDepth(taxonomy.getDepth());
        existingTaxonomy.setLevel(taxonomy.getLevel());
        existingTaxonomy.setChildren(taxonomy.getChildren());

        return taxonomyRepository.save(existingTaxonomy);
    }

    @Override
    public void deleteTaxonomy(Long id) {
        taxonomyRepository.deleteById(id);
    }
}
