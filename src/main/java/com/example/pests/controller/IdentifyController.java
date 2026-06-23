// IdentifyController.java
package com.example.pests.controller;

import com.example.pests.dto.ApiResponse;
import com.example.pests.entity.DetectionResult;
import com.example.pests.service.DetectionService;
import com.example.pests.dto.ApiResponse;
import com.example.pests.entity.DetectionResult;
import com.example.pests.service.DetectionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/identify")
public class IdentifyController {

    private final DetectionService  detectionService;

    @Autowired
    public IdentifyController(DetectionService detectionService) {
        this.detectionService = detectionService;
    }

    @PostMapping
    public ApiResponse<DetectionResult > detectPest(
            @RequestParam("file") MultipartFile file,
            @RequestParam("algorithm") String algorithm
    ) {
        DetectionResult result = detectionService.processImage(file, algorithm);
        return ApiResponse.success(result);
    }

    // TODO: 增加一个查询接口
}