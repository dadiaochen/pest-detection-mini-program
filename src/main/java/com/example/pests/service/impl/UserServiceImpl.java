package com.example.pests.service.impl;

import com.example.pests.dto.LoginRequest;
import com.example.pests.dto.RegisterRequest;
import com.example.pests.dto.UpdateUserRequest;
import com.example.pests.entity.User;
import com.example.pests.exception.ResourceNotFoundException;
import com.example.pests.exception.ValidationException;
import com.example.pests.repository.UserRepository;
import com.example.pests.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.IOException;
import java.time.Instant;
import java.util.UUID;

@Service
public class UserServiceImpl implements UserService {
    @Value("${my.images.realpath}")
    private String realPath;

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;

    public UserServiceImpl(UserRepository userRepository, PasswordEncoder passwordEncoder) {
        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
    }

    @Override
    public User authenticate(LoginRequest request) {
        User user = userRepository.findByUsername(request.getUsername())
                .orElseThrow(() -> new ValidationException("用户名或密码错误"));

        if (!passwordEncoder.matches(request.getPassword(), user.getPassword())) {
            throw new ValidationException("用户名或密码错误");
        }

        return user;
    }

    @Override
    public void register(RegisterRequest request) {
        if (userRepository.existsByUsername(request.getUsername())) {
            throw new ValidationException("用户名已存在");
        }

        if (!request.getPassword().equals(request.getConfirmPassword())) {
            throw new ValidationException("两次密码输入不一致");
        }

        User user = new User();
        user.setUsername(request.getUsername());
        user.setPassword(passwordEncoder.encode(request.getPassword()));
        user.setRole("USER"); // 明确设置用户角色
        user.setAvatarUrl("/images/default-avatar.png"); // 设置默认头像
        user.setCreatedAt(Instant.now()); // 设置创建时间
        userRepository.save(user);
    }


    @Override
    public void uploadimage(MultipartFile image, String userName){
        String ext = image.getOriginalFilename().substring(image.getOriginalFilename().lastIndexOf("."));
        String newFileName = UUID.randomUUID().toString() + ext;
        try {
            image.transferTo(new File(realPath + "/" + newFileName));
        } catch (IOException e) {
            throw new RuntimeException(e);
        }

        User user = userRepository.findByUsername(userName)
               .orElseThrow(() -> new ResourceNotFoundException("用户不存在"));
        user.setAvatarUrl(newFileName);
        userRepository.save(user);
    }

    @Override
    public Page<User> getUsers(int page, int size, String name) {
        PageRequest pageable = PageRequest.of(page, size);
        if (name != null && !name.isEmpty()) {
            return userRepository.findByUsernameContaining(name, pageable);
        } else {
            return userRepository.findAll(pageable);
        }
    }

    @Override
    public User createUser(User user) {
        // 确保用户名唯一
        if (userRepository.existsByUsername(user.getUsername())) {
            throw new ValidationException("用户名已存在");
        }
        user.setCreatedAt(Instant.now());
        if (user.getAvatarUrl() == null || user.getAvatarUrl().isEmpty()) {
            user.setAvatarUrl("/images/default-avatar.png");
        }
        if (user.getPassword() != null && !user.getPassword().isEmpty()) {
            user.setPassword(passwordEncoder.encode(user.getPassword()));
        }
        return userRepository.save(user);
    }


    @Override
    public User updateUser(Long id, User user) {
        User existingUser = userRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("用户不存在"));

        // 仅当密码字段被修改时加密
        if (user.getPassword() != null && !user.getPassword().isEmpty()) {
            existingUser.setPassword(passwordEncoder.encode(user.getPassword()));
        }
        existingUser.setUsername(user.getUsername());
        existingUser.setRole(user.getRole()); // 添加角色字段更新

        return userRepository.save(existingUser);
    }

    @Override
    public void deleteUser(Long id) {
        if (!userRepository.existsById(id)) {
            throw new ResourceNotFoundException("用户不存在");
        }
        userRepository.deleteById(id);
    }

    @Override
    public User updatebyUser(Long userId ,  String  username , String password) {
        return userRepository.findById(userId)
                .map(user -> {
                    // 更新用户名（可选）
                    if (username != null && !username.isBlank()) {
                        user.setUsername(username);
                    }

                    // 更新密码（可选）
                    if (password != null && !password.isBlank()) {
                        user.setPassword(passwordEncoder.encode(password));
                    }

                    return userRepository.save(user);
                })
                .orElseThrow(() -> new ResourceNotFoundException("用户不存在"));
    }
}