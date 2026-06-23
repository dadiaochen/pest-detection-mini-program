package com.example.pests.service.impl;

import com.example.pests.dto.PestDetailDTO;
import com.example.pests.entity.Pest;
import com.example.pests.exception.ResourceNotFoundException;
import com.example.pests.repository.PestRepository;
import com.example.pests.service.PestService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.stream.Collectors;

// src/main/java/com/pest/service/impl/PestServiceImpl.java
@Service
public class PestServiceImpl implements PestService {

    private final PestRepository pestRepository;

    @Autowired
    public PestServiceImpl(PestRepository pestRepository) {
        this.pestRepository = pestRepository;
    }

//    @Override
//    public List<Pest> searchPests(String keyword) {
//        return pestRepository.searchByKeyword(keyword.toLowerCase());
//    }

    @Override
    public List<PestDetailDTO> searchPests(String keyword) {
        List<Pest> pests = pestRepository.searchByKeyword(keyword);
        return pests.stream().map(this::toDetailDTO).collect(Collectors.toList());
    }

    private PestDetailDTO toDetailDTO(Pest pest) {
        // 这里根据你的实体结构提取分类信息
        return new PestDetailDTO(
                pest.getName(),
                pest.getScientificName(),
                pest.getSpecies().getParent().getParent().getName(), // order
                pest.getSpecies().getParent().getName(),             // family
                pest.getSpecies().getName(),                         // genus
                pest.getSpecies().getName(),                         // species
                pest.getImagePath(),
                pest.getMorphology(),
                pest.getHarms(),
                pest.getMeasures()
        );
    }

    @Override
    public Pest getPestById(Long id) { // 实现接口方法
        return pestRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("害虫信息不存在 ID: " + id));
    }
}