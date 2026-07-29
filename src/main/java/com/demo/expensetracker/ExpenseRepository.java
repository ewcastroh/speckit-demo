package com.demo.expensetracker;

import org.springframework.data.jpa.repository.JpaRepository;

public interface ExpenseRepository extends JpaRepository<Expense, Long> {
    // NOTE FOR THE DEMO: /speckit.plan will extend this interface with an
    // aggregation query for category totals. Left minimal on purpose.
}
