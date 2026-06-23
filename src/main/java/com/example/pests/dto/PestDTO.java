// src/main/java/com/pest/dto/PestDTO.java
package com.example.pests.dto;

import lombok.Data;
import java.util.List;

@Data
public class PestDTO {
    private Long id;
    private String name;
    private String scientificName;
    private String morphology;
    private String imagePath;
    private List<String> harms;
    private List<String> measures;

    // 分类信息
    private String order;   // 目
    private String family;  // 科
    private String genus;   // 属
    private String species; // 种
}