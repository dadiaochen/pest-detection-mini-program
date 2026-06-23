// src/main/java/com/pest/controller/HomeController.java
package com.example.pests.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HomeController {

    @GetMapping("/")
    public String home() {
        return "欢迎访问害虫检测平台";
    }

    @GetMapping("/status")
    public String status() {
        return "系统运行正常";
    }
}