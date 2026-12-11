package com.youdao.tutor.controller;

import com.youdao.tutor.entity.Question;
import com.youdao.tutor.service.QuestionService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api")
public class QuestionController {

    private final QuestionService questionService;

    public QuestionController(QuestionService questionService) {
        this.questionService = questionService;
    }

    @GetMapping("/questions")
    public List<Question> search(@RequestParam String kw) {
        return questionService.search(kw);
    }

    @GetMapping("/questions/{id}")
    public Question detail(@PathVariable Long id) {
        return questionService.findById(id);
    }

    @GetMapping("/questions/hot")
    public List<Question> hot(@RequestParam(defaultValue = "5") int n) {
        return questionService.topHot(n);
    }
}
