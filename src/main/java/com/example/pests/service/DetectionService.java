package com.example.pests.service;

import com.example.pests.entity.DetectionResult;
import org.springframework.web.multipart.MultipartFile;

public interface DetectionService {
    DetectionResult processImage(MultipartFile file, String algorithm);
}