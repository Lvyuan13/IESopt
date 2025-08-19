import numpy as np
import matplotlib.pyplot as plt

class PV(object):
    def __init__(self,eta_pv,kpv,Ppv_s,G_s,Tpv_s):
        self.eta_pv= eta_pv
        self.kpv= kpv
        # rated power
        self.Ppv_s= Ppv_s
        # rated radiation
        self.G_s= G_s
        # rated_temperature
        self.Tpv_s = Tpv_s
    def out(self,G,T):
        P = self.eta_pv * self.Ppv_s * G * (1 + self.kpv*(T-self.Tpv_s)) /self.G_s
        return P

    @property
    def ini_cost(self):
        investment = self.Ppv_s * 250
        return investment

    def operation_cost(self,G,T):
        P = self.out(G,T)
        operation_cost = P *5
        return operation_cost

class EleCell(object):
    def __init__(self,eta_ele,P_ele_max,P_ele_climb):
        self.eta_ele= eta_ele
        self.P_ele_max= P_ele_max
        self.P_ele_climb= P_ele_climb

    def out(self,P_ele):
        H_ele = self.eta_ele * P_ele
        return H_ele

    @property
    def ini_cost(self):
        investment = self.P_ele_max * 367
        return investment

    def operation_cost(self,P_ele):
        operation_cost = P_ele * 7.34
        return operation_cost

class H_tank(object):
    """
    Hydrone tank
    """
    def __init__(self,Emin,Emax,Hmin,Hmax,eta_ht_charge,eta_ht_disch):
        # maximum state
        self.Emin= Emin
        # minimum state
        self.Emax= Emax
        # minimum and maximum output
        self.Hmin= Hmin
        self.Hmax= Hmax
        # charge and discharge efficiency
        self.eta_ht_charge= eta_ht_charge
        self.eta_ht_disch= eta_ht_disch
    def out(self,E_last,H_charge,H_disch):
        E_now = E_last + self.eta_ht_charge * H_charge - self.eta_ht_disch * H_disch
        return E_now

    @property
    def ini_cost(self):
        investment = self.Emax * 80
        return investment

    def operation_cost(self,E_last,H_charge,H_disch):
        operation_cost = (H_charge + H_disch)*1.6
        return operation_cost


class GT(object):
    def __init__(self,eta_GT,miu_CT):
        self.eta_GT= eta_GT
        self.miu_CT= miu_CT
    def out_Power(self,VCT,Qliv):
        # Caloric value
        P = VCT * Qliv *self.eta_GT
        return P
    def out_Heat(self,VCT,Qliv):
        Q = VCT * Qliv *self.eta_GT*(1-self.eta_GT-self.miu_CT)/self.eta_GT
        return Q

    @property
    def ini_cost(self):
        pass

    def operation_cost(self,VCT,Qliv):
        P = self.out_Power(VCT,Qliv)
        operation_cost = P * 11.68
        return operation_cost


class AbChiller(object):
    def __init__(self,COP_AC):
        self.COP_AC= COP_AC
    def out(self,Q):
        """
        return cooling load
        :param Q:
        :return:
        """
        return Q*self.COP_AC
    def operation_cost(self,Q):
        return Q*4.5

class EleChiller(object):
    def __init__(self,COP_EC):
        self.COP_EC= COP_EC
    def out(self,Pec):
        Q = Pec*self.COP_EC
        return Q

    def operation_cost(self,Pec):
        return Pec*2.6

class HeatRecorery(object):
    def __init__(self,eta_HR):
        self.eta_HR= eta_HR
    def out(self,Q):
        heat =Q*self.eta_HR
        return heat

    def operation_cost(self,Q):
        return Q*0.44

class GasBoiler(object):
    def __init__(self,eta_GB):
        self.eta_GB= eta_GB
    def out(self,Q):
        Q_GB =Q*self.eta_GB
        return Q_GB

    def operation_cost(self,Q):
        return Q * 0.5

class Battery(object):
    def __init__(self,eta_Ba):
        self.eta_Ba= eta_Ba
    def out(self,E_last,H_charge,H_disch):
        E_now = E_last + self.eta_Ba * H_charge - self.eta_Ba * H_disch
        return E_now
    def ini_cost(self):
        pass
    def operation_cost(self,E_last,H_charge,H_disch):
        operation_cost = (H_charge + H_disch)*2
        return operation_cost

