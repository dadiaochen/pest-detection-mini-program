package com.example.pests.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;

// 修改后的DTO
@Data
@AllArgsConstructor
@NoArgsConstructor // 新增无参构造
public class PestDetailDTO {
    private String name;
    private String scientificName;
    private String order;       // 确保数据库映射字段为 taxonomy_order 时添加注解
    private String family;
    private String genus;
    private String species;
    private String image;       // 对应数据库 image_path 字段
    private String morphology;  // 对应数据库 morphology 字段
    private List<String> harms; // 对应数据库 harms（需JSON转换）
    private List<String> measures; // 对应数据库 prevention_measures（需JSON转换）
}