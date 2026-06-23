package com.example.pests.controller;

import com.example.pests.dto.ApiResponse;
import com.example.pests.dto.PestDetailDTO;
import com.example.pests.entity.Pest;
import com.example.pests.service.PestService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

// src/main/java/com/pest/controller/SearchController.java
@RestController
@RequestMapping("/api/search")
public class SearchController {

    private final PestService pestService;

    @Autowired // 通过构造器注入
    public SearchController(PestService pestService) {
        this.pestService = pestService;
    }

    @GetMapping
    public ApiResponse<List<PestDetailDTO>> searchPests(@RequestParam String keyword) {
        return ApiResponse.success(pestService.searchPests(keyword)); // 通过实例调用
    }
}