// src/main/java/com/pest/repository/DetectionRepository.java
package com.example.pests.repository;

import com.example.pests.entity.DetectionResult;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.LocalDateTime;
import java.util.List;

public interface DetectionRepository extends JpaRepository<DetectionResult, Long> {

    // 按用户查询检测记录
    List<DetectionResult> findByUserId(Long userId);

    // 按算法类型查询
    List<DetectionResult> findByAlgorithm(String algorithm);

    // 按时间范围查询（自定义JPQL）
    @Query("SELECT d FROM DetectionResult d WHERE d.detectionTime BETWEEN :start AND :end")
    List<DetectionResult> findByDetectionTimeBetween(
            @Param("start") LocalDateTime start,
            @Param("end") LocalDateTime end
    );
}