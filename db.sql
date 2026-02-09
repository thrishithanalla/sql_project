-- View: active_issues
CREATE OR REPLACE VIEW active_issues AS
SELECT i.id, s.name AS student_name, b.title AS book_title, i.issue_date, i.due_date
FROM issues i
JOIN students s ON i.student_id = s.id
JOIN books b ON i.book_id = b.id
WHERE i.return_date IS NULL;

-- Stored Procedure: issue_book
DELIMITER //
CREATE PROCEDURE issue_book(IN p_student_id INT, IN p_book_id INT, IN p_due_date DATE)
BEGIN
    DECLARE v_available INT;
    
    -- Check availability
    SELECT available_quantity INTO v_available FROM books WHERE id = p_book_id;
    
    IF v_available > 0 THEN
        -- Insert issue record
        INSERT INTO issues (student_id, book_id, issue_date, due_date) 
        VALUES (p_student_id, p_book_id, CURDATE(), p_due_date);
        
        -- Decrease available quantity
        UPDATE books SET available_quantity = available_quantity - 1 WHERE id = p_book_id;
    ELSE
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Book not available';
    END IF;
END //
DELIMITER ;

-- Trigger: calculate_fine_on_return
DELIMITER //
CREATE TRIGGER calculate_fine_on_return
AFTER UPDATE ON issues
FOR EACH ROW
BEGIN
    DECLARE v_days_late INT;
    DECLARE v_fine_amount DECIMAL(10,2);
    
    -- Check if return_date is being set (was null, now not null) or changed
    IF NEW.return_date IS NOT NULL AND (OLD.return_date IS NULL OR OLD.return_date != NEW.return_date) THEN
        IF NEW.return_date > NEW.due_date THEN
            SET v_days_late = DATEDIFF(NEW.return_date, NEW.due_date);
            SET v_fine_amount = v_days_late * 10.00; -- Fine is 10 units per day
            
            -- Insert or update fine
            INSERT INTO fines (issue_id, amount, paid) 
            VALUES (NEW.id, v_fine_amount, 0)
            ON DUPLICATE KEY UPDATE amount = v_fine_amount;
        END IF;
    END IF;
END //
DELIMITER ;
