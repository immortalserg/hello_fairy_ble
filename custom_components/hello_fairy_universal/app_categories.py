"""Android app category identifiers, not BLE product IDs.

Source: ProductInfoProvider.java, CN_The_Curtain_Light_* constants.
These identifiers are descriptive only and never authorize BLE commands.
"""

CURTAIN_APP_CATEGORIES: dict[int, str] = {
    855855: "10_30",
    39039: "12_11",
    354354: "200_10_20",
    40040: "20_10",
    843843: "20_20",
    129129: "20_20_129",
    955955: "20_20_60",
    11400843: "20_20_NEW",
    60400955: "20_20_NEW_60",
    36036: "20_27",
    151151: "20_27_ESP32",
    315315: "225_15_15",
    355355: "225_15_15_PublicDomain",
    309309: "256_12_13",
    356356: "260_20_13_356",
    29029: "30_30",
    956956: "40_10_60",
    807807: "40_20_60",
    28028: "40_40",
    964964: "40_40_ESP32",
    359359: "450_30_15_356",
    360360: "500_50_10_356",
    361361: "520_40_13_356",
    362362: "800_40_20_356",
    963963: "80_20_ESP32",
    844844: "80_27_Joint",
    850850: "900X4_Splice",
    667667: "BLE256",
    962962: "BLE702_27_26",
    819819: "BLE800_40_20",
    666666: "BLE900",
    703703: "FreeJoint",
    225225: "xx_xx_Public",
}
