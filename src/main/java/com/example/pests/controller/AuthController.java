package com.example.pests.controller;

import com.example.pests.dto.ApiResponse;
import com.example.pests.dto.LoginRequest;
import com.example.pests.dto.RegisterRequest;
import com.example.pests.entity.User;
import com.example.pests.service.UserService;
import io.swagger.annotations.Api;
import io.swagger.annotations.ApiOperation;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    @Autowired
    private UserService userService;

    @PostMapping("/login")
    public ApiResponse<User> login(@Valid @RequestBody LoginRequest request) {
        User user = userService.authenticate(request);
        return ApiResponse.success(user);
    }

    @PostMapping("/register")
    public ApiResponse<Void> register(@Valid @RequestBody RegisterRequest request) {
        userService.register(request);
        return ApiResponse.success();
    }

    @PostMapping("/uploadavatar")
    public ApiResponse<Void> uploadavatar(@RequestParam("image") MultipartFile image,
                                          @RequestParam("userName") String userName) {
        System.out.println("Received upload request for user: " + userName); // 添加日志调试
        userService.uploadimage(image, userName);
        return ApiResponse.success();
    }

    @PostMapping("/updatebyuser")
    public ApiResponse<User> updatebyUser(@Valid @RequestParam Long userId,
                                          @Valid @RequestParam String username,
                                          @Valid @RequestParam String password) {
        User updatedUser = userService.updatebyUser(userId, username, password);
        return ApiResponse.success(updatedUser);
    }
}