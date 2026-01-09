-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: e_commerce
-- ------------------------------------------------------
-- Server version	8.0.43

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
-- Table structure for table `addreview`
--

DROP TABLE IF EXISTS `addreview`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `addreview` (
  `reviewid` int unsigned NOT NULL AUTO_INCREMENT,
  `rating` enum('1','2','3','4','5') NOT NULL,
  `reviewtext` longtext,
  `itemid` binary(16) NOT NULL,
  `userid` binary(16) NOT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`reviewid`),
  KEY `itemid` (`itemid`),
  KEY `userid` (`userid`),
  CONSTRAINT `addreview_ibfk_1` FOREIGN KEY (`itemid`) REFERENCES `items` (`itemid`),
  CONSTRAINT `addreview_ibfk_2` FOREIGN KEY (`userid`) REFERENCES `userdata` (`userid`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `addreview`
--

LOCK TABLES `addreview` WRITE;
/*!40000 ALTER TABLE `addreview` DISABLE KEYS */;
INSERT INTO `addreview` VALUES (1,'3','not bad',_binary 'cu¾‰Ü›\ð ^°\èz«\ê•',_binary '§jyn\à•\ð ^°\èz«\ê•','2026-01-06 11:31:56'),(2,'4','good',_binary 'cu¾‰Ü›\ð ^°\èz«\ê•',_binary '§jyn\à•\ð ^°\èz«\ê•','2026-01-06 12:45:18'),(3,'1','bad',_binary 'UeKÜ›\ð ^°\èz«\ê•',_binary '§jyn\à•\ð ^°\èz«\ê•','2026-01-06 15:28:32');
/*!40000 ALTER TABLE `addreview` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `admindata`
--

DROP TABLE IF EXISTS `admindata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admindata` (
  `adminid` binary(16) NOT NULL,
  `username` varchar(50) NOT NULL,
  `useremail` varchar(100) NOT NULL,
  `userpassword` varbinary(255) NOT NULL,
  `useraddress` varchar(255) NOT NULL,
  `agree` enum('on','off') DEFAULT NULL,
  `filename` varchar(50) DEFAULT NULL,
  `phone` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`adminid`),
  UNIQUE KEY `useremail` (`useremail`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admindata`
--

LOCK TABLES `admindata` WRITE;
/*!40000 ALTER TABLE `admindata` DISABLE KEYS */;
INSERT INTO `admindata` VALUES (_binary 'nH\ça\ÚK\ð ^°\èz«\ê•','yogi','yogivenkatanrayana@gmail.com',_binary '$2b$12$ehthZ0b3em/LhKEsrnFebeEHlrqXtgRBjG.rr8wVG2sdk77PVcnZ.','Moghalrajpuram','on',NULL,'9000045451');
/*!40000 ALTER TABLE `admindata` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `items`
--

DROP TABLE IF EXISTS `items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `items` (
  `itemid` binary(16) NOT NULL,
  `item_name` varchar(255) NOT NULL,
  `item_about` longtext,
  `item_desc` longtext,
  `item_cost` decimal(20,4) DEFAULT NULL,
  `item_quantity` bigint DEFAULT NULL,
  `item_category` enum('home_applience','fashion','electronics','grocery','toys','sports') DEFAULT NULL,
  `added_by` binary(16) NOT NULL,
  `filename` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`itemid`),
  KEY `added_by` (`added_by`),
  CONSTRAINT `items_ibfk_1` FOREIGN KEY (`added_by`) REFERENCES `admindata` (`adminid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `items`
--

LOCK TABLES `items` WRITE;
/*!40000 ALTER TABLE `items` DISABLE KEYS */;
INSERT INTO `items` VALUES (_binary 'UeKÜ›\ð ^°\èz«\ê•','Lymio Jackets || Jacket for men || Lightweight Outwear Jacket (J-04-06)','men jackets || bomber jacket for men || Lightweight Outwear Sportswear Bomber Jacket\r\nType:Bomber\r\nSleeve Length:Long Sleeve\r\nFit Type:Regular Fit\r\nPlease Noted - Only upper part of Only shirt is given Not inner t shirt and No any Accessories given','Material compositionPolyester\r\nStyleBomber Jacket\r\nFit typeRegular\r\nLengthStandard Length\r\nPatternSolid\r\nCare instructionsMachine Wash\r\nCountry of OriginIndia',800.0000,15,'fashion',_binary 'nH\ça\ÚK\ð ^°\èz«\ê•','E2hT1f.jpg'),(_binary 'cu¾‰Ü›\ð ^°\èz«\ê•','Nivia Crater Volleyball with Ball Pump Volleyball - Size: 4 (Pack of 2, Yellow/Blue)','Suitable for: Wet & Soft Outdoor surfaces, All Indoor Surface\r\nWeight: 350-390 g\r\nOuter Material: Rubber\r\nWater Resistant','Brand	Nivia\r\nMaterial	Rubber\r\nColour	Yellow/Blue\r\nAge Range (Description)	Adult\r\nItem Weight	450 Grams',550.0000,20,'sports',_binary 'nH\ça\ÚK\ð ^°\èz«\ê•','F9tU7j.jpg'),(_binary '†A>\Û\â\ð ^°\èz«\ê•','Nervfit Maverick 1.78\" AMOLED Luxury Smart Watch with Always-On Display, Bluetooth Calling, AI Voice Assistant, IP68 Waterproof, Heart Rate & SpO2 Monitor, and 100+ Sports Modes','1.78\" Super AMOLED with Always ON Display: Experience a vibrant, edge-to-edge display with easy navigation through the Functional Crown feature, designed for seamless user interaction.','Operating System	android, ios\r\nMemory Storage Capacity	128 MB\r\nSpecial Feature	Always On Display\r\nBattery Capacity	300 Milliamp Hours\r\nConnectivity Technology	Bluetooth',850.0000,10,'electronics',_binary 'nH\ça\ÚK\ð ^°\èz«\ê•','Y3kS1v.webp');
/*!40000 ALTER TABLE `items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `order_id` int unsigned DEFAULT NULL,
  `item_id` binary(16) DEFAULT NULL,
  `item_name` longtext,
  `item_price` decimal(10,2) NOT NULL,
  `quantity` int unsigned DEFAULT NULL,
  `subtotal` decimal(10,2) DEFAULT NULL,
  `item_category` enum('home_appliences','fashion','electronics','grocery','toys','sports') DEFAULT NULL,
  `image_name` varchar(15) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `order_id` (`order_id`),
  KEY `item_id` (`item_id`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`),
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`item_id`) REFERENCES `items` (`itemid`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,1,_binary 'UeKÜ›\ð ^°\èz«\ê•','Lymio Jackets || Jacket for men || Lightweight Outwear Jacket (J-04-06)',800.00,1,800.00,'fashion','E2hT1f.jpg'),(2,1,_binary 'cu¾‰Ü›\ð ^°\èz«\ê•','Nivia Crater Volleyball with Ball Pump Volleyball - Size: 4 (Pack of 2, Yellow/Blue)',550.00,1,550.00,'sports','F9tU7j.jpg'),(3,1,_binary '†A>\Û\â\ð ^°\èz«\ê•','Nervfit Maverick 1.78\" AMOLED Luxury Smart Watch with Always-On Display, Bluetooth Calling, AI Voice Assistant, IP68 Waterproof, Heart Rate & SpO2 Monitor, and 100+ Sports Modes',850.00,1,850.00,'electronics','Y3kS1v.webp'),(4,2,_binary 'cu¾‰Ü›\ð ^°\èz«\ê•','Nivia Crater Volleyball with Ball Pump Volleyball - Size: 4 (Pack of 2, Yellow/Blue)',550.00,1,550.00,'sports','F9tU7j.jpg'),(5,2,_binary '†A>\Û\â\ð ^°\èz«\ê•','Nervfit Maverick 1.78\" AMOLED Luxury Smart Watch with Always-On Display, Bluetooth Calling, AI Voice Assistant, IP68 Waterproof, Heart Rate & SpO2 Monitor, and 100+ Sports Modes',850.00,1,850.00,'electronics','Y3kS1v.webp');
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `razorpay_orderid` varchar(100) DEFAULT NULL,
  `razorpay_paymentid` varchar(100) DEFAULT NULL,
  `userid` binary(16) NOT NULL,
  `total_amount` decimal(10,2) NOT NULL,
  `delivery` decimal(10,2) NOT NULL,
  `tax` decimal(10,2) NOT NULL,
  `grand_total` decimal(10,2) DEFAULT NULL,
  `status` varchar(100) DEFAULT 'paid',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `userid` (`userid`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`userid`) REFERENCES `userdata` (`userid`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,'order_RyuqUft6jpqHgu','pay_Ryur0MDVo198hw',_binary '§jyn\à•\ð ^°\èz«\ê•',2200.00,40.00,110.00,2350.00,'paid','2026-01-02 12:16:16'),(2,'order_RzInDWv2b7H8Qo','pay_RzInXq4kGY3nBg',_binary '§jyn\à•\ð ^°\èz«\ê•',1400.00,40.00,70.00,1510.00,'paid','2026-01-03 11:41:41');
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `userdata`
--

DROP TABLE IF EXISTS `userdata`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `userdata` (
  `userid` binary(16) NOT NULL,
  `username` varchar(50) NOT NULL,
  `useremail` varchar(50) NOT NULL,
  `password` varbinary(255) NOT NULL,
  `gender` enum('male','female','others') DEFAULT NULL,
  `phone` varchar(10) NOT NULL,
  `address` text NOT NULL,
  PRIMARY KEY (`userid`),
  UNIQUE KEY `useremail` (`useremail`),
  UNIQUE KEY `phone` (`phone`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `userdata`
--

LOCK TABLES `userdata` WRITE;
/*!40000 ALTER TABLE `userdata` DISABLE KEYS */;
INSERT INTO `userdata` VALUES (_binary '§jyn\à•\ð ^°\èz«\ê•','Yogi','yogivenkatanrayana@gmail.com',_binary '$2b$12$ISrm75ck0vjCmW0UQI6yMujj0eCHUdEhy.JZA9fEnqlqmexkuUDQq','male','9874563210','Vijayawada');
/*!40000 ALTER TABLE `userdata` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-01-09 11:48:53
