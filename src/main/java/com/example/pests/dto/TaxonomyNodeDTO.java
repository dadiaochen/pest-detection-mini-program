package com.example.pests.dto;

import lombok.Data;
import java.util.List;

@Data
public class TaxonomyNodeDTO {
    private Long id;
    private String name;
    private String level;
    private List<TaxonomyNodeDTO> children;
}