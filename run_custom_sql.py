import pymysql

# Connect
conn = pymysql.connect(host='localhost', user='root', password='root', database='project1')
cursor = conn.cursor()

commands = [
    "DROP VIEW IF EXISTS active_issues",
    """
    CREATE VIEW active_issues AS
    SELECT i.id, s.name AS student_name, b.title AS book_title, i.issue_date, i.due_date
    FROM issues i
    JOIN students s ON i.student_id = s.id
    JOIN books b ON i.book_id = b.id
    WHERE i.return_date IS NULL
    """,
    "DROP PROCEDURE IF EXISTS issue_book",
    """
    CREATE PROCEDURE issue_book(IN p_student_id INT, IN p_book_id INT, IN p_due_date DATE)
    BEGIN
        DECLARE v_available INT;
        SELECT available_quantity INTO v_available FROM books WHERE id = p_book_id;
        IF v_available > 0 THEN
            INSERT INTO issues (student_id, book_id, issue_date, due_date) 
            VALUES (p_student_id, p_book_id, CURDATE(), p_due_date);
            UPDATE books SET available_quantity = available_quantity - 1 WHERE id = p_book_id;
        ELSE
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Book not available';
        END IF;
    END
    """,
    "DROP TRIGGER IF EXISTS calculate_fine_on_return",
    """
    CREATE TRIGGER calculate_fine_on_return
    AFTER UPDATE ON issues
    FOR EACH ROW
    BEGIN
        DECLARE v_days_late INT;
        DECLARE v_fine_amount DECIMAL(10,2);
        IF NEW.return_date IS NOT NULL AND (OLD.return_date IS NULL OR OLD.return_date != NEW.return_date) THEN
            IF NEW.return_date > NEW.due_date THEN
                SET v_days_late = DATEDIFF(NEW.return_date, NEW.due_date);
                SET v_fine_amount = v_days_late * 10.00;
                INSERT INTO fines (issue_id, amount, paid) 
                VALUES (NEW.id, v_fine_amount, 0)
                ON DUPLICATE KEY UPDATE amount = v_fine_amount;
            END IF;
        END IF;
    END
    """
]

print("Running custom SQL...")
for cmd in commands:
    try:
        cursor.execute(cmd)
        print(f"Executed: {cmd[:40]}...")
    except Exception as e:
        print(f"Error executing {cmd[:40]}... : {e}")

conn.commit()
conn.close()
print("Done.")
