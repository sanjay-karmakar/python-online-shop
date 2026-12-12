-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 12, 2026 at 12:54 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `python_online_shop`
--

-- --------------------------------------------------------

--
-- Table structure for table `products`
--

CREATE TABLE `products` (
  `id` int(11) NOT NULL,
  `category_id` int(11) NOT NULL,
  `name` varchar(150) NOT NULL,
  `slug` varchar(150) NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `compare_at_price` decimal(10,2) DEFAULT NULL,
  `main_image` varchar(255) DEFAULT NULL,
  `short_description` text DEFAULT NULL,
  `description` text DEFAULT NULL,
  `shipping_info` text DEFAULT NULL,
  `is_featured` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  `updated_at` datetime DEFAULT NULL,
  `deleted_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `products`
--

INSERT INTO `products` (`id`, `category_id`, `name`, `slug`, `price`, `compare_at_price`, `main_image`, `short_description`, `description`, `shipping_info`, `is_featured`, `created_at`, `updated_at`, `deleted_at`) VALUES
(1, 1, 'Leather Bifold Wallet', 'leather-bifold-wallet', 34.99, 44.99, 'https://picsum.photos/seed/leather-bifold-wallet-1/800/1000', 'Slim genuine leather wallet with 6 card slots.', '<p>Handcrafted from full-grain leather, this bifold wallet ages beautifully and stays slim in your pocket.</p><ul><li>6 card slots and 2 bill compartments</li><li>RFID-blocking lining</li><li>Full-grain leather</li></ul>', '<p>Free standard shipping on orders over $50. Delivered in 3-5 business days. Easy 30-day returns.</p>', 1, '2026-12-05 00:10:50', NULL, NULL),
(2, 1, 'Classic Aviator Sunglasses', 'classic-aviator-sunglasses', 29.99, NULL, 'https://picsum.photos/seed/classic-aviator-sunglasses-1/800/1000', 'Timeless aviator frames with UV400 lenses.', '<p>A lightweight metal frame paired with polarised lenses gives you clear vision and full UV400 protection.</p><ul><li>Polarised lenses</li><li>Lightweight metal frame</li><li>Includes hard case</li></ul>', '<p>Ships within 2 business days. Free returns within 30 days.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(3, 1, 'Merino Wool Beanie', 'merino-wool-beanie', 22.00, 28.00, 'https://picsum.photos/seed/merino-wool-beanie-1/800/1000', 'Soft, warm beanie in fine merino wool.', '<p>Knitted from itch-free merino wool to keep you warm without the bulk. One size fits most.</p><ul><li>100% merino wool</li><li>One size</li><li>Hand wash cold</li></ul>', '<p>Free standard shipping on orders over $50. Delivered in 3-5 business days.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(4, 1, 'Minimalist Analog Watch', 'minimalist-analog-watch', 79.99, 99.99, 'https://picsum.photos/seed/minimalist-analog-watch-1/800/1000', 'Clean dial, stainless steel case, leather strap.', '<p>A understated everyday watch with a sapphire-coated glass face and a reliable quartz movement.</p><ul><li>40 mm stainless steel case</li><li>Genuine leather strap</li><li>3 ATM water resistance</li></ul>', '<p>Free express shipping on orders over $75. 30-day returns. 1-year warranty.</p>', 1, '2026-12-05 00:10:50', NULL, NULL),
(5, 2, 'Everyday Canvas Tote', 'everyday-canvas-tote', 24.99, NULL, 'https://picsum.photos/seed/everyday-canvas-tote-1/800/1000', 'Roomy heavyweight canvas tote with inner pocket.', '<p>Carry your groceries, books or gym kit in this sturdy canvas tote with reinforced handles.</p><ul><li>12 oz cotton canvas</li><li>Inner zip pocket</li><li>Machine washable</li></ul>', '<p>Free standard shipping on orders over $50. Easy 30-day returns.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(6, 2, 'Urban Commuter Backpack', 'urban-commuter-backpack', 64.99, 79.99, 'https://picsum.photos/seed/urban-commuter-backpack-1/800/1000', 'Water-resistant 22L backpack with laptop sleeve.', '<p>Built for daily commutes, this backpack fits a 15-inch laptop and keeps your gear organised and dry.</p><ul><li>22 litre capacity</li><li>Padded laptop sleeve</li><li>Water-resistant fabric</li></ul>', '<p>Free standard shipping on orders over $50. Delivered in 3-5 business days.</p>', 1, '2026-12-05 00:10:50', NULL, NULL),
(7, 2, 'Leather Crossbody Bag', 'leather-crossbody-bag', 54.99, NULL, 'https://picsum.photos/seed/leather-crossbody-bag-1/800/1000', 'Compact crossbody with an adjustable strap.', '<p>Just big enough for your phone, keys and wallet. The adjustable strap lets you wear it crossbody or on the shoulder.</p><ul><li>Soft vegan leather</li><li>Magnetic snap closure</li><li>Adjustable strap</li></ul>', '<p>Ships within 2 business days. Free returns within 30 days.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(8, 4, 'Ceramic Coffee Mug Set', 'ceramic-coffee-mug-set', 27.99, 34.99, 'https://picsum.photos/seed/ceramic-coffee-mug-set-1/800/1000', 'Set of 4 glazed stoneware mugs, 350 ml each.', '<p>Hand-glazed stoneware mugs that keep drinks warm and look great on any shelf.</p><ul><li>Set of 4</li><li>Dishwasher and microwave safe</li><li>350 ml capacity</li></ul>', '<p>Free standard shipping on orders over $50. Packed securely to prevent breakage.</p>', 1, '2026-12-05 00:10:50', NULL, NULL),
(9, 4, 'Scented Soy Candle', 'scented-soy-candle', 16.99, NULL, 'https://picsum.photos/seed/scented-soy-candle-1/800/1000', 'Cedar and vanilla candle with a 40-hour burn time.', '<p>Hand-poured soy wax with a cotton wick for a clean, even burn and a warm, woody scent.</p><ul><li>40-hour burn time</li><li>Cedar and vanilla fragrance</li><li>Reusable glass jar</li></ul>', '<p>Ships within 2 business days. Free returns within 30 days.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(10, 4, 'Linen Throw Blanket', 'linen-throw-blanket', 49.99, 59.99, 'https://picsum.photos/seed/linen-throw-blanket-1/800/1000', 'Soft stonewashed linen throw, 130 x 170 cm.', '<p>A breathable linen throw that adds texture to a sofa or bed and gets softer with every wash.</p><ul><li>100% stonewashed linen</li><li>130 x 170 cm</li><li>Machine washable</li></ul>', '<p>Free standard shipping on orders over $50. Delivered in 3-5 business days.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(11, 4, 'Woven Storage Basket', 'woven-storage-basket', 32.50, NULL, 'https://picsum.photos/seed/woven-storage-basket-1/800/1000', 'Handwoven seagrass basket with sturdy handles.', '<p>Keep blankets, toys or laundry tidy with this handwoven basket. Natural fibres, built to last.</p><ul><li>Handwoven seagrass</li><li>Two carry handles</li><li>40 cm wide</li></ul>', '<p>Ships within 3 business days. 30-day returns.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(12, 3, 'Essential Crew Neck Tee', 'essential-crew-neck-tee', 19.99, 24.99, 'https://picsum.photos/seed/essential-crew-neck-tee-1/800/1000', 'A soft everyday tee with a classic fit.', '<p>Made from 100% combed cotton, this crew neck tee is breathable, lightweight and gets softer with every wash.</p><ul><li>Regular fit</li><li>Ribbed collar</li><li>Machine washable</li></ul>', '<p>Free standard shipping on orders over $50. Delivered in 3-5 business days. Easy 30-day returns.</p>', 1, '2026-12-05 00:10:50', NULL, NULL),
(13, 3, 'Classic Pullover Hoodie', 'classic-pullover-hoodie', 49.99, 59.99, 'https://picsum.photos/seed/classic-pullover-hoodie-1/800/1000', 'Brushed fleece hoodie with a kangaroo pocket.', '<p>Our best-selling hoodie in heavyweight brushed fleece. Cosy inside, smooth outside, and built to last.</p><ul><li>350 GSM fleece</li><li>Adjustable drawstring hood</li><li>Front kangaroo pocket</li></ul>', '<p>Free standard shipping on orders over $50. Delivered in 3-5 business days.</p>', 1, '2026-12-05 00:10:50', NULL, NULL),
(14, 3, 'Lightweight Windbreaker', 'lightweight-windbreaker', 69.99, 89.99, 'https://picsum.photos/seed/lightweight-windbreaker-1/800/1000', 'Water-resistant shell that packs down small.', '<p>Stay dry and comfortable with this lightweight, water-resistant windbreaker. Packs into its own pocket for travel.</p><ul><li>Water-resistant finish</li><li>Adjustable hood</li><li>Zippered hand pockets</li></ul>', '<p>Free express shipping on orders over $75. 30-day returns.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(15, 3, 'Slim Fit Chinos', 'slim-fit-chinos', 44.99, NULL, 'https://picsum.photos/seed/slim-fit-chinos-1/800/1000', 'Stretch cotton chinos with a tapered leg.', '<p>Smart enough for the office and comfortable enough for the weekend. A touch of stretch keeps them moving with you.</p><ul><li>98% cotton, 2% elastane</li><li>Slim, tapered fit</li><li>Machine washable</li></ul>', '<p>Ships within 2 business days. Free returns within 30 days.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(16, 5, 'Classic White Sneakers', 'classic-white-sneakers', 59.99, 74.99, 'https://picsum.photos/seed/classic-white-sneakers-1/800/1000', 'Clean leather-look sneakers that go with everything.', '<p>A minimalist low-top sneaker with a cushioned insole and durable rubber outsole for all-day wear.</p><ul><li>Vegan leather upper</li><li>Cushioned insole</li><li>Non-slip rubber sole</li></ul>', '<p>Free standard shipping on orders over $50. Free size exchanges within 30 days.</p>', 1, '2026-12-05 00:10:50', NULL, NULL),
(17, 5, 'Trail Running Shoes', 'trail-running-shoes', 84.99, 104.99, 'https://picsum.photos/seed/trail-running-shoes-1/800/1000', 'Grippy, breathable shoes built for rough terrain.', '<p>An aggressive tread and a protective toe cap keep you steady on rocky trails, while the mesh upper stays cool.</p><ul><li>Multi-directional lugs</li><li>Breathable mesh upper</li><li>Cushioned midsole</li></ul>', '<p>Free express shipping on orders over $75. Free size exchanges within 30 days.</p>', 0, '2026-12-05 00:10:50', NULL, NULL),
(18, 5, 'Leather Chelsea Boots', 'leather-chelsea-boots', 109.99, NULL, 'https://picsum.photos/seed/leather-chelsea-boots-1/800/1000', 'Polished leather boots with elastic side panels.', '<p>A sleek pull-on boot with a stacked heel and flexible side gussets. Dress them up or down.</p><ul><li>Full-grain leather</li><li>Elastic side panels</li><li>Leather-lined interior</li></ul>', '<p>Free express shipping. Free size exchanges within 30 days.</p>', 1, '2026-12-05 00:10:50', NULL, NULL);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `products`
--
ALTER TABLE `products`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `slug` (`slug`),
  ADD KEY `category_id` (`category_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `products`
--
ALTER TABLE `products`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `products`
--
ALTER TABLE `products`
  ADD CONSTRAINT `products_ibfk_1` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
