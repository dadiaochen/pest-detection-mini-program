package com.example.pests.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(
        name = "taxonomy",
        indexes = {
                @Index(name = "idx_taxonomy_parent_id", columnList = "parent_id"),
                @Index(name = "idx_taxonomy_parent_level", columnList = "parent_id, level"),
                @Index(name = "idx_taxonomy_level_depth", columnList = "level, depth")
        }
)
@Getter
@Setter
public class Taxonomy {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 100)
    private String name;

    @Column(name = "scientific_name", length = 150)
    private String scientificName;

    @Column(nullable = false, length = 20)
    private String level;

    @Column(nullable = false)
    private Integer depth;

    @ManyToOne(fetch = FetchType.EAGER)
    @JoinColumn(name = "parent_id")
    private Taxonomy parent;

    @OneToMany(mappedBy = "parent", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
    private List<Taxonomy> children = new ArrayList<>();
}
