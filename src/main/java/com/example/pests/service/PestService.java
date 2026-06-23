package com.example.pests.service;

import com.example.pests.dto.PestDetailDTO;
import com.example.pests.entity.Pest;

import java.util.List;

// src/main/java/com/pest/service/PestService.java
public interface PestService {
    List<PestDetailDTO> searchPests(String keyword);
    Pest getPestById(Long id);
}