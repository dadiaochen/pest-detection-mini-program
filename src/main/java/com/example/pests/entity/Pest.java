package com.example.pests.entity;

import jakarta.persistence.*;
import lombok.Data;

import java.util.ArrayList;
import java.util.List;

@Data
@Entity
@Table(
        name = "pest",
        indexes = {
                @Index(name = "idx_pest_species_id", columnList = "species_id"),
                @Index(name = "idx_pest_name", columnList = "name"),
                @Index(name = "idx_pest_scientific_name", columnList = "scientific_name")
        }
)
public class Pest {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 100)
    private String name;

    @Column(name = "scientific_name", length = 150)
    private String scientificName;

    @Column(columnDefinition = "TEXT")
    private String morphology;

    @Column(name = "image_path", length = 500)
    private String imagePath;

    @ElementCollection
    @CollectionTable(
            name = "pest_harms",          // 指定集合表名
            joinColumns = @JoinColumn(name = "pest_id"),  // 指定外键列名
            indexes = @Index(name = "idx_pest_harms_pest_id", columnList = "pest_id")
    )
    @Column(name = "harm_description")  // 指定值列名
    private List<String> harms = new ArrayList<>();

    @ElementCollection
    @CollectionTable(
            name = "pest_measures",        // 指定集合表名
            joinColumns = @JoinColumn(name = "pest_id"),  // 指定外键列名
            indexes = @Index(name = "idx_pest_measures_pest_id", columnList = "pest_id")
    )
    @Column(name = "measure_description")          // 指定值列名
    private List<String> measures = new ArrayList<>();

    @ManyToOne
    @JoinColumn(name = "species_id")
    private Taxonomy species; // 关联到种级分类

}
