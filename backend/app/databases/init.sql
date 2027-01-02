CREATE TABLE IF NOT EXISTS corrections (
  id INT AUTO_INCREMENT PRIMARY KEY,
  product_id VARCHAR(40) NOT NULL,
  review TEXT NOT NULL,
  old_cluster INT NOT NULL,
  new_cluster INT NOT NULL
);
