-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: staysync
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `staysync`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `staysync` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `staysync`;

--
-- Table structure for table `bookings`
--

DROP TABLE IF EXISTS `bookings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `bookings` (
  `booking_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `room_id` int NOT NULL,
  `check_in` date NOT NULL,
  `check_out` date NOT NULL,
  `guests` int NOT NULL DEFAULT '1',
  `total_amount` decimal(12,2) NOT NULL,
  `status` enum('pending','confirmed','cancelled','completed') DEFAULT 'pending',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`booking_id`),
  KEY `fk_booking_user` (`user_id`),
  KEY `fk_booking_room` (`room_id`),
  CONSTRAINT `fk_booking_room` FOREIGN KEY (`room_id`) REFERENCES `rooms` (`room_id`),
  CONSTRAINT `fk_booking_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `chk_booking_dates` CHECK ((`check_out` > `check_in`))
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `bookings`
--

LOCK TABLES `bookings` WRITE;
/*!40000 ALTER TABLE `bookings` DISABLE KEYS */;
INSERT INTO `bookings` VALUES (1,1,5,'2026-12-01','2026-12-04',1,3600000.00,'completed','2026-12-01 08:30:45'),(2,1,3,'2026-12-01','2026-12-04',2,1350000.00,'completed','2026-12-01 08:56:42'),(3,1,4,'2026-12-01','2026-12-04',1,2550000.00,'completed','2026-12-01 09:14:24'),(4,1,1,'2026-12-01','2026-12-11',2,3500000.00,'cancelled','2026-12-01 09:39:34'),(5,1,2,'2026-12-01','2026-12-10',1,4950000.00,'cancelled','2026-12-01 09:49:26'),(6,1,1,'2026-12-01','2026-12-09',1,2800000.00,'completed','2026-12-01 09:55:50'),(7,1,4,'2026-12-16','2026-12-18',1,1700000.00,'cancelled','2026-12-01 09:58:43'),(8,3,3,'2026-12-17','2026-12-18',2,450000.00,'cancelled','2026-12-01 10:41:28'),(9,3,1,'2026-12-11','2026-12-18',1,2450000.00,'completed','2026-12-01 10:44:33'),(10,1,2,'2026-12-24','2026-12-26',1,1100000.00,'cancelled','2026-12-01 10:49:13'),(11,1,3,'2026-12-30','2026-12-31',1,450000.00,'completed','2026-12-01 10:53:45'),(12,1,2,'2026-12-02','2026-12-03',2,550000.00,'cancelled','2026-12-01 21:17:37'),(13,1,2,'2026-12-18','2026-12-25',2,3850000.00,'cancelled','2026-12-01 21:18:18'),(14,1,2,'2026-12-17','2026-12-24',2,3850000.00,'completed','2026-12-01 21:27:27'),(15,4,2,'2026-12-02','2026-12-04',1,1100000.00,'confirmed','2026-12-02 02:26:44'),(16,4,5,'2026-12-10','2026-12-11',1,1200000.00,'confirmed','2026-12-02 02:32:32'),(17,5,2,'2026-12-25','2026-12-26',1,550000.00,'confirmed','2026-12-02 03:18:02'),(18,5,5,'2026-12-23','2026-12-25',1,2400000.00,'pending','2026-12-02 03:19:33'),(19,4,3,'2026-12-22','2026-12-24',1,900000.00,'cancelled','2026-12-02 03:21:07');
/*!40000 ALTER TABLE `bookings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payments`
--

DROP TABLE IF EXISTS `payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payments` (
  `payment_id` int NOT NULL AUTO_INCREMENT,
  `booking_id` int NOT NULL,
  `amount` decimal(12,2) NOT NULL,
  `payment_method` varchar(50) DEFAULT NULL,
  `payment_proof` varchar(255) DEFAULT NULL,
  `status` enum('pending','verified','rejected') DEFAULT 'pending',
  `transaction_reference` varchar(100) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`payment_id`),
  KEY `fk_payment_booking` (`booking_id`),
  CONSTRAINT `fk_payment_booking` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`booking_id`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments`
--

LOCK TABLES `payments` WRITE;
/*!40000 ALTER TABLE `payments` DISABLE KEYS */;
INSERT INTO `payments` VALUES (1,1,3600000.00,'Bank Transfer',NULL,'verified','awdw','2026-12-01 08:37:58'),(2,2,1350000.00,'E-Wallet','2_1796140662_Screenshot_2026-09-19_171856.png','verified','digidaw','2026-12-01 08:57:42'),(3,3,2550000.00,'Bank Transfer','3_1796141814_Screenshot_2.png','verified','digidaw','2026-12-01 09:16:55'),(4,4,3500000.00,'Bank Transfer','4_1796143803_Screenshot_1.png','rejected','awdw','2026-12-01 09:50:04'),(5,6,2800000.00,'Bank Transfer','6_1796144226_Screenshot_3.png','verified','digidaw','2026-12-01 09:57:07'),(6,7,1700000.00,'E-Wallet','7_1796144330_Screenshot_3.png','rejected','digidaw','2026-12-01 09:58:51'),(7,8,450000.00,'Bank Transfer','8_1796146899_Screenshot_1.png','rejected','awdw','2026-12-01 10:41:39'),(8,9,2450000.00,'E-Wallet','9_1796147222_Screenshot_2.png','verified','digidaw','2026-12-01 10:47:03'),(9,10,1100000.00,'Bank Transfer','10_1796147359_Screenshot_3.png','rejected',NULL,'2026-12-01 10:49:20'),(10,11,450000.00,'Bank Transfer','11_1796147634_Screenshot_3.png','rejected','digidaw','2026-12-01 10:53:55'),(11,11,450000.00,'E-Wallet','11_1796147673_Screenshot_2.png','verified','digidaw','2026-12-01 10:54:34'),(12,14,3850000.00,'Bank Transfer','14_1796185667_Screenshot_1.png','verified','digidaw','2026-12-01 21:27:47'),(13,15,1100000.00,'Bank Transfer','15_1796203759_test.png','verified','Holiday','2026-12-02 02:29:20'),(14,16,1200000.00,'E-Wallet','16_1796206499_test.png','verified','Holiday','2026-12-02 03:15:00'),(15,17,550000.00,'E-Wallet','17_1796206691_test.png','verified','Holiday','2026-12-02 03:18:12'),(16,18,2400000.00,'E-Wallet','18_1796206789_test.png','rejected','Holiday','2026-12-02 03:19:50');
/*!40000 ALTER TABLE `payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `rooms`
--

DROP TABLE IF EXISTS `rooms`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `rooms` (
  `room_id` int NOT NULL AUTO_INCREMENT,
  `room_number` varchar(20) NOT NULL,
  `room_type` varchar(100) NOT NULL,
  `description` text,
  `price_per_night` decimal(12,2) NOT NULL,
  `capacity` int NOT NULL DEFAULT '1',
  `status` enum('available','maintenance') DEFAULT 'available',
  `image` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`room_id`),
  UNIQUE KEY `room_number` (`room_number`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `rooms`
--

LOCK TABLES `rooms` WRITE;
/*!40000 ALTER TABLE `rooms` DISABLE KEYS */;
INSERT INTO `rooms` VALUES (1,'103','Standard Room','Comfortable standard room',350000.00,2,'maintenance',NULL,'2026-12-01 13:14:35'),(2,'101','Deluxe Room','Spacious deluxe room',550000.00,2,'available',NULL,'2026-12-01 13:14:35'),(3,'201','Superior Room','Modern superior room',450000.00,2,'available',NULL,'2026-12-01 13:14:35'),(4,'202','Family Room','Room suitable for families',850000.00,4,'available',NULL,'2026-12-01 13:14:35'),(5,'301','Executive Suite','Premium executive suite',1200000.00,3,'available',NULL,'2026-12-01 13:14:35');
/*!40000 ALTER TABLE `rooms` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `full_name` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `role` enum('customer','admin') DEFAULT 'customer',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'anjing','anjing@gmail.com','scrypt:32768:8:1$fmXIthHdTbe4Qugu$e498398f1d3a4a71e0c73f4673187ef4cdaa96057bfd5493a421e3c69abfe4ab8bb33cf3291c12e5fc43c56fc5528e626009ed967f88eb11bfebf3ca11e1463f','081217371313','customer','2026-12-01 06:31:41'),(2,'StaySync Administrator','admin@staysync.com','scrypt:32768:8:1$xPBkBXhb8CY2tGnw$7dfff8fc2cace4bc9d28bcc2b5b9da8ca0b891da6aad81abfa17b25ff081142a487d4039b5ca53258d82eed2f8e5453f84b85cd40840238bfe5b4c522dc58164','080000000000','admin','2026-12-01 13:48:22'),(3,'donsky','anjing1@gmail.com','scrypt:32768:8:1$1dhJtkqZR6wwdOOX$cf723ffe565c0ac5c0e2b3d0f62a950b5e09e9c3a3c25473dd0efc06bb2501401200dec355595225ced5c17fb9502e444123097e7460bb0e79c27eb0a1112f30','081217371313','customer','2026-12-01 10:18:49'),(4,'test','test@gmail.com','scrypt:32768:8:1$J0Lmo0PAHofhNcoN$41c1795e245cc5b217abac5ec2e2bc610456a46d1a0906031a8bff95d07f61da1e7169a65150941d81906acf6ff2c8728a6f5b1132f68b5f3488d0eb60a4e4eb','081212121212','customer','2026-12-02 02:23:14'),(5,'test1','test1@gmail.com','scrypt:32768:8:1$jQAVwmRtIDn5tEHX$9294d5dbe23df80cace810f887dc2198127ef26bb81e5613fd63c4041254114c6f5e668f6288bbb1da246032593e99716a727e5c3cf0aad6f603f31f8a5e26bd','0813131313131','customer','2026-12-02 03:08:46');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'staysync'
--

--
-- Dumping routines for database 'staysync'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-03  0:51:57
