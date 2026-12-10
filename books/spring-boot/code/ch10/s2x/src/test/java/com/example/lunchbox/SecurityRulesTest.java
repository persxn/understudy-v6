package com.example.lunchbox;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.nio.charset.StandardCharsets;
import java.util.Base64;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest(properties = {
        "spring.datasource.url=jdbc:h2:mem:test",
        "payment.key=pay_test_FAKE_0000" })
@AutoConfigureMockMvc
class SecurityRulesTest {

    @Autowired
    MockMvc mvc;

    @Autowired
    StudentStore students;

    @Autowired
    PasswordEncoder encoder;

    String login(String name, String password, String role) {
        if (students.find(name).isEmpty()) {
            students.add(new Student(name, encoder.encode(password), role));
        }
        String pair = name + ":" + password;
        return "Basic " + Base64.getEncoder().encodeToString(pair.getBytes(StandardCharsets.UTF_8));
    }

    @Test
    void menuIsOpenToEveryone() throws Exception {
        mvc.perform(get("/menu"))
                .andExpect(status().isOk());
    }

    @Test
    void allOrdersNeedALogin() throws Exception {
        mvc.perform(get("/orders"))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void wrongPasswordIsRefusedEvenOnTheMenu() throws Exception {
        login("Asha", "idli123", "STUDENT");
        String wrong = login("Asha", "idli999", "STUDENT");
        mvc.perform(get("/menu").header("Authorization", wrong))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void studentMayNotReadAllOrders() throws Exception {
        String asha = login("Asha", "idli123", "STUDENT");
        mvc.perform(get("/orders").header("Authorization", asha))
                .andExpect(status().isForbidden());
    }

    @Test
    void studentMayNotChangeAPrice() throws Exception {
        String asha = login("Asha", "idli123", "STUDENT");
        mvc.perform(put("/menu/Idli").header("Authorization", asha)
                        .contentType(MediaType.APPLICATION_JSON).content("{\"price\": 5}"))
                .andExpect(status().isForbidden());
    }

    @Test
    void staffMayReadAllOrders() throws Exception {
        String meera = login("Meera", "dosa456", "STAFF");
        mvc.perform(get("/orders").header("Authorization", meera))
                .andExpect(status().isOk());
    }

    @Test
    void addressesNobodyOpenedNeedALogin() throws Exception {
        mvc.perform(get("/debug/students"))
                .andExpect(status().isUnauthorized());
    }
}
