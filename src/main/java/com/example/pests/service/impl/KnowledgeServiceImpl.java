package com.example.pests.service.impl;

import com.example.pests.dto.PestDetailDTO;
import com.example.pests.entity.Pest;
import com.example.pests.entity.Taxonomy;
import com.example.pests.exception.ResourceNotFoundException;
import com.example.pests.repository.PestRepository;
import com.example.pests.repository.TaxonomyRepository;
import com.example.pests.service.KnowledgeService;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import java.util.*;

@Service
public class KnowledgeServiceImpl implements KnowledgeService {

    private final TaxonomyRepository taxonomyRepository;
    private final PestRepository pestRepository;

    @Value("${app.upload.path:/images}")
    private String uploadPath;

    public KnowledgeServiceImpl(TaxonomyRepository taxonomyRepository, PestRepository pestRepository) {
        this.taxonomyRepository = taxonomyRepository;
        this.pestRepository = pestRepository;
    }

    @Override
    public List<Long> findSpeciesIdByPestName(String pestName) {
        List<Pest> pests = pestRepository.searchByKeyword(pestName);
        List<Long> speciesIds = new ArrayList<>();
        for (Pest pest : pests) {
            if (pest.getSpecies() != null && pest.getSpecies().getId() != null) {
                speciesIds.add(pest.getSpecies().getId());
            }
        }
        return speciesIds;
    }

    @Override
    public PestDetailDTO getPestDetail(Long speciesId) {
        // 获取分类信息
        Taxonomy species = taxonomyRepository.findById(speciesId)
                .orElseThrow(() -> new ResourceNotFoundException("物种不存在"));

        // 获取害虫详情信息
        Pest pestDetail = pestRepository.findBySpeciesId(speciesId)
                .orElse(null);

        // 获取各级分类信息
        String genusName = species.getParent() != null ? species.getParent().getName() : "";
        String familyName = species.getParent() != null && species.getParent().getParent() != null ?
                species.getParent().getParent().getName() : "";
        String orderName = species.getParent() != null && species.getParent().getParent() != null &&
                species.getParent().getParent().getParent() != null ?
                species.getParent().getParent().getParent().getName() : "";

        // 构建返回数据，如果找到害虫详情则使用详情数据，否则返回基本信息
        if (pestDetail != null) {
            // 处理图片路径
            String imagePath = pestDetail.getImagePath();
            
            // 如果是 null，给默认图
            if (imagePath == null || imagePath.isEmpty()) {
                imagePath = "/images/default-pest.jpg";
            } 
            // 如果已经是网络图片(http开头)，直接用
            else if (imagePath.startsWith("http")) {
                // do nothing
            }
            // 如果是本地路径 (无论是否以 / 开头)，都加上服务器地址
            else {
                // 去掉开头的 / 防止双斜杠 (可选，但推荐)
                if (imagePath.startsWith("/")) {
                    imagePath = imagePath.substring(1);
                }
                // 返回相对路径，由小程序端统一拼接线上 API 域名。
                imagePath = "/" + imagePath;
            }

            return new PestDetailDTO(
                    pestDetail.getName(),
                    pestDetail.getScientificName(),
                    orderName,
                    familyName,
                    genusName,
                    species.getName(),
                    imagePath,
                    pestDetail.getMorphology(),
                    pestDetail.getHarms(),
                    pestDetail.getMeasures()
            );
        } else {
            // 没有对应害虫详情时返回基本分类信息
            return new PestDetailDTO(
                    species.getName(),
                    species.getName(),
                    orderName,
                    familyName,
                    genusName,
                    species.getName(),
                    "/images/default-pest.jpg",
                    "暂无形态特征描述",
                    List.of("暂无危害信息"),
                    List.of("暂无防治措施")
            );
        }
    }

    @Override
    public List<Map<String, Object>> getTaxonomyTree() {
        List<Taxonomy> rootNodes = taxonomyRepository.findRootNodes();
        return formatTaxonomyTree(rootNodes);
    }

    /**
     * 将分类层次结构格式化为前端需要的树形结构
     */
    private List<Map<String, Object>> formatTaxonomyTree(List<Taxonomy> nodes) {
        List<Map<String, Object>> result = new ArrayList<>();

        for (Taxonomy node : nodes) {
            Map<String, Object> nodeMap = new HashMap<>();
            nodeMap.put("id", node.getId());
            nodeMap.put("name", node.getName());
            nodeMap.put("level", node.getLevel());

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
}
