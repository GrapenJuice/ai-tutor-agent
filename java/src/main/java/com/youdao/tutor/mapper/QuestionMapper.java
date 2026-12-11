package com.youdao.tutor.mapper;

import com.youdao.tutor.entity.Question;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.util.List;

@Mapper
public interface QuestionMapper {

    @Select("SELECT id, title, topic, answer, analysis, hot " +
            "FROM question_bank " +
            "WHERE title LIKE CONCAT('%', #{kw}, '%') OR topic LIKE CONCAT('%', #{kw}, '%')")
    List<Question> search(@Param("kw") String kw);

    @Select("SELECT id, title, topic, answer, analysis, hot " +
            "FROM question_bank WHERE id = #{id}")
    Question findById(@Param("id") Long id);

    @Select("SELECT id, title, topic, answer, analysis, hot " +
            "FROM question_bank ORDER BY hot DESC LIMIT #{n}")
    List<Question> topHot(@Param("n") int n);
}
