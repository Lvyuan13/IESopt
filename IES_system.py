from Equipment_models import PV,EleCell,H_tank,GT,AbChiller,EleChiller,HeatRecorery,GasBoiler,Battery

def Ele_price(timePoint):
    if timePoint <= 7:
        price = 0.0641
    elif timePoint <= 12:
        price = 0.12
    elif timePoint <= 14:
        price = 0.0925
    elif timePoint <= 18:
        price = 0.12
    else:
        price = 0.0925

    return price

class NG_H2_Blend(object):
    Qliv_H2 = 0.5*(12.74+10.79)
    Qliv_NG = 0.5*(39.14+33.50)
    def __init__(self,ratio):
        self.ratio = ratio
    def out(self):
        Qliv = self.ratio * self.Qliv_H2 + (1-self.ratio) * self.Qliv_NG
        return Qliv

def get_parameters():
    """

    :return:
    """
    # PV #
    eta_pv = 0.2  # not checked
    kpv = 0.47  # temperature coefficient
    Ppv_s = 500  # rated output power [kW]
    Tpv_s = 25  # rated temperature [C]
    G_s = 1000  # rated light irradation [W*m^-2]
    PV_equip = PV(eta_pv, kpv, Ppv_s, G_s,Tpv_s)

    #  electrolytic cell
    eta_ele = 0.95
    P_ele_max = 200 # not checked
    P_ele_climb = P_ele_max * 0.3 # not checked
    EleCell_equip = EleCell(eta_ele, P_ele_max, P_ele_climb)

    # Hydrogen storage tank
    Emin = 50
    Emax = 1000
    Hmin = 50  # not checked
    Hmax = 100 # not checked
    eta_ht_charge = 0.95
    eta_ht_discharge = 0.95
    H_tank_equip = H_tank(Emin,Emax,Hmin,Hmax,eta_ht_charge,eta_ht_discharge)

    # Gas turbine
    eta_GT = 0.35
    miu_CT = 0.3 #not checked
    GT_equip = GT(miu_CT,eta_GT)

    # Aborbtion chiller
    COP_AC = 0.7
    AbChiller_equip = AbChiller(COP_AC)

    # electricity chiller
    COP_EC = 3
    EleChill_equip = EleChiller(COP_EC)

    # Heta recovery system
    eta_HR = 0.80
    HR_equip = HeatRecorery(eta_HR)

    # Gas boiler
    eta_GB = 0.75
    GasBoiler_equip = GasBoiler(eta_GB)

    return PV_equip,EleCell_equip,H_tank_equip,GT_equip,AbChiller_equip,EleChill_equip,HR_equip,GasBoiler_equip


class IES(object):
    Caloric_NS = 100
    def __init__(self,PV_equip:PV,
                 EleCell_equip:EleCell,
                 H_tank_equip:H_tank,
                 GT_equip:GT,
                 Abs_chiller_equip:AbChiller,
                 EleChiller_equip:EleChiller,
                 HeatRecorery_equip:HeatRecorery,
                 GasBoiler_equip:GasBoiler,
                 Battery_equip:Battery,):
        self.PV_equip=PV_equip
        self.EleCell_equip=EleCell_equip
        self.H_tank_equip=H_tank_equip
        self.GT_equip=GT_equip
        self.Abs_chiller_equip=Abs_chiller_equip
        self.EleChiller_equip=EleChiller_equip
        self.HeatRecorery_equip=HeatRecorery_equip
        self.GasBoiler_equip=GasBoiler_equip
        self.Battery_equip=Battery_equip

    def operation(self, T_DB, G_PV, E_tank_last, E_batter_last, ele_Bat2Cell,
                  ele_Bat2Grid, VGT, VBoiler, Q_abschiller,Pele_chiller):
        PV_electricity = self.PV_equip.out(G_PV,T_DB)
        E_Batter_now = self.Battery_equip.out(E_batter_last,PV_electricity,ele_Bat2Cell,ele_Bat2Grid)
        Hout = self.EleCell_equip.out(ele_Bat2Cell)
        E_tank_now = self.H_tank_equip.out(E_tank_last, Hout,0)
        GT_electricity = self.GT_equip.out_Power(VGT, Qliv=self.Caloric_NS)
        GT_heat = self.GT_equip.out_Heat(VGT, Qliv=self.Caloric_NS)
        Boil_heat = self.GasBoiler_equip.out(Q=VBoiler * self.Caloric_NS)
        CL_abs_chiller = self.Abs_chiller_equip.out(Q_abschiller)
        CL_ele_chiller = self.EleChiller_equip.out(Pele_chiller)

        Ele_supply = ele_Bat2Grid + GT_electricity
        Heat_supply = Boil_heat + GT_heat - Q_abschiller
        CL_supply = CL_abs_chiller + CL_ele_chiller

        return E_Batter_now,E_tank_now,Ele_supply,Heat_supply,CL_supply

    def _set_anal_load(self):
        pass

    def get_daily_load(self):
        pass

    def daily_operation(self,load_arr,solar_arr,E_tank_ini,E_batter_ini,
                        ele_Bat2Cell_arr,ele_Bat2Grid_arr,VGT_arr,
                        VBoiler_arr, Q_abschiller_arr,Pele_chiller_arr):
        E_tank_arr = 24*[0]
        E_batter_arr = 24*[0]
        for i,load in enumerate(load_arr):
            if i == 0:
                E_tank_last = E_tank_ini
                E_batter_last = E_batter_ini
            else:
                E_tank_last = E_tank_arr[i-1]
                E_batter_last = E_batter_arr[i-1]
            solar_irdation = solar_arr[i]










