# Schneid-MR12 - Integrate Schneid MR12 Controller and derivatives into Homeassistant

This integration connects to Schneid MR12 Heating controllers via the Subcommunication interface. 
It includes also a custom card, to visualize the heating system.
Connection is established via the COMC interface.

The Integration is provided as is - there is no liability for the impact to your heating system.

Tested with:
- Schneid MR12 Firmware Rev. 34
---

<div align="center">
  <img src="https://raw.githubusercontent.com/dev-git-usr/ha-schneid-mr12/master/images/symbol.jpeg" alt="Home Assistant Schneid MR12 integration Logo" width="300"/>

  # HA-MCP — Manage Home Assistant with AI

  <!-- mcp-name: io.github.homeassistant-ai/ha-mcp -->

  <p align="center">
    <a href="https://github.com/dev-git-usr/ha-schneid-mr12/releases"><img src="https://img.shields.io/github/v/release/dev-git-usr/ha-schneid-mr12" alt="Release"></a>
    <a href="https://github.com/dev-git-usr/ha-schneid-mr12/blob/master/LICENSE"><img src="https://img.shields.io/github/license/dev-git-usr/ha-schneid-mr12.svg" alt="License"></a>
    <br>
    <a href="https://github.com/dev-git-usr/ha-schneid-mr12/commits/master"><img src="https://img.shields.io/github/commit-activity/m/dev-git-usr/ha-schneid-mr12.svg" alt="Activity"></a>
    <a href="https://github.com/sponsors/dev-git-usr"><img src="https://img.shields.io/badge/GitHub_Sponsors-☕-blueviolet" alt="GitHub Sponsors"></a>
  </p>

  <p align="center">
    <a href="https://my.home-assistant.io/redirect/marketplace_repository/?owner=dev-git-usr&amp;repository=ha-schneid-mr12&amp;category=integration"><img src="https://my.home-assistant.io/badges/marketplace_repository.svg" alt="Open HA-Schneid-MR12 in the Home Assistant Marketplace" height="40"></a>
  </p>
</div>

## Custom Card
<div align="center">
  <img src="https://raw.githubusercontent.com/dev-git-usr/ha-schneid-mr12/master/images/custom_card.png" alt="Home Assistant Custom Card for Visualisation" />
</div>

---

## 🚀 Get Started

Get the custom Integration installed with the button below and follow the configuration steps.

<p>
    <a href="https://my.home-assistant.io/redirect/marketplace_repository/?owner=dev-git-usr&amp;repository=ha-schneid-mr12&amp;category=integration"><img src="https://my.home-assistant.io/badges/marketplace_repository.svg" alt="Open HA-Schneid-MR12 in the Home Assistant Marketplace" height="40"></a>
</p>

1. **Install and restart.**
2. Setup COMC on your MR12
  1. Install a RS485 card or install the three COMC Jumpers for direct UART Access
  2. Setup COMC for Subcommunication
  3. Note the configured Baudrate for COMC (tested with 38400 baud)
  4. Note the Address of the MR12 on COMC
3. Connect to MR12 COMC with serial interface
  1. Use a USART TTL to USB Converter with galvanic isolation to connect the UART directly to your Homeassistant PC
  2. Use ESP Home with a Serial Proxy
4. Setup integration
  1. Create a new Device within the Schneid MR12 Integration, configure the serial interface to use the device address and the baudrate from Step 3 
  2. Check the entitys - you should be ready to go
5. Optionaly you can add the schneid-mr12-hydraulics card to the dashboard (shipped with the integration)
6. The integration is only tested with a very limited setup - if there are missing or false informations please open an issue or feel free to make a pull-request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](https://github.com/dev-git-usr/ha-schneid-mr12/blob/master/LICENSE) file for details.

---

## 👥 Contributors

### Maintainers

- **[@dev-git-usr](https://github.com/dev-git-usr)** — Project creator.

---

## 💬 Community

- **[Issue Tracker](https://github.com/dev-git-usr/ha-schneid-mr12/issues)** — Report bugs, request features, or suggest tool behavior improvements.