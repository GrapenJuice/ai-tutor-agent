package com.youdao.tutor.service;

import com.youdao.tutor.entity.Question;
import com.youdao.tutor.mapper.QuestionMapper;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class QuestionService {

    private final QuestionMapper questionMapper;

    /**
     * 内存缓存占位：先跑通逻辑（零依赖）。
     * 装了 Redis 后，替换为 StringRedisTemplate（见下方注释代码），
     * 即可测出"缓存命中率"，这是简历里要写的数据。
     */
    private final ConcurrentHashMap<String, List<Question>> cache = new ConcurrentHashMap<>();

    public QuestionService(QuestionMapper questionMapper) {
        this.questionMapper = questionMapper;
    }

    public List<Question> search(String kw) {
        // 命中缓存直接返回
        List<Question> cached = cache.get(kw);
        if (cached != null) {
            return cached;
        }
        // miss：查 MySQL 并回填缓存
        List<Question> list = questionMapper.search(kw);
        cache.put(kw, list);
        return list;
    }

    public Question findById(Long id) {
        return questionMapper.findById(id);
    }

    public List<Question> topHot(int n) {
        return questionMapper.topHot(n);
    }

    /*
     * Redis 版 search（装了 Redis 后打开 pom.xml 依赖 + application.yml 配置，再替换上面的 search）：
     *
     * private final StringRedisTemplate redis;
     *
     * public List<Question> search(String kw) {
     *     String key = "q:" + kw;
     *     String cached = redis.opsForValue().get(key);
     *     if (cached != null) {
     *         return objectMapper.readValue(cached, new TypeReference<>() {});
     *     }
     *     List<Question> list = questionMapper.search(kw);
     *     redis.opsForValue().set(key, objectMapper.writeValueAsString(list),
     *                             10, TimeUnit.MINUTES);
     *     return list;
     * }
     */
}
