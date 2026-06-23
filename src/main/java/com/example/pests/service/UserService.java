// UserService.java
package com.example.pests.service;

import com.example.pests.dto.LoginRequest;
import com.example.pests.dto.RegisterRequest;
import com.example.pests.dto.UpdateUserRequest;
import com.example.pests.entity.User;
import org.springframework.data.domain.Page;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.multipart.MultipartFile;

public interface UserService {
    // 认证相关
    User authenticate(LoginRequest request);
    void register(RegisterRequest request);

    void uploadimage(MultipartFile image, String userName);
    // 用户管理扩展
    Page<User> getUsers(int page, int size, String name);
    User createUser(User user);
    User updateUser(Long id, User user);
    void deleteUser(Long id);
    User updatebyUser( Long userId ,  String  username , String password);
}