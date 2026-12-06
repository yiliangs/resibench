from build import report, G
import json

T = 0.25   # demising
P = 0.12   # partition
C = 0.15   # core / corridor wall

walls = [
    # --- structure / demising ---
    dict(path=[[11.55,1.86],[11.55,6.60]], thickness=T),          # unit0 east
    dict(path=[[16.30,0.00],[16.30,14.32]], thickness=T),         # unit2 west
    dict(path=[[11.55,4.31],[16.30,4.31]], thickness=C),          # stair south
    dict(path=[[15.97,4.31],[15.97,6.60]], thickness=C),          # stair east
    # --- public corridor ---
    dict(path=[[1.60,6.60],[16.30,6.60]], thickness=C),           # corridor south
    dict(path=[[1.60,8.28],[16.30,8.28]], thickness=C),           # corridor north
    # --- core enclosures (unit1 side) ---
    dict(path=[[12.92,10.02],[14.68,10.02]], thickness=C),        # elevator north
    dict(path=[[12.92,8.28],[12.92,10.02]], thickness=C),         # elevator west
    dict(path=[[14.86,10.20],[15.97,10.20]], thickness=C),        # shaft north
    dict(path=[[14.86,8.28],[14.86,10.20]], thickness=C),         # shaft west
    # --- unit 0 ---
    dict(path=[[7.40,-0.50],[7.40,6.60]], thickness=P),           # habitable west / service east
    dict(path=[[0.00,3.60],[4.90,3.60]], thickness=P),            # bedroom / living (south)
    dict(path=[[4.90,3.60],[4.90,6.60]], thickness=P),            # bedroom / living (east-north)
    dict(path=[[7.40,3.00],[11.55,3.00]], thickness=P),           # kitchen / hall+bath
    dict(path=[[9.30,3.00],[9.30,6.60]], thickness=P),            # hall / bathroom
    # --- unit 1 ---
    dict(path=[[0.30,16.50],[10.60,16.50]], thickness=P),         # wing balcony
    dict(path=[[0.30,14.02],[10.60,14.02]], thickness=P),         # wing / middle (doors)
    dict(path=[[5.60,8.28],[5.60,14.02]], thickness=P),           # hall west
    dict(path=[[7.60,8.28],[7.60,14.02]], thickness=P),           # hall east
    dict(path=[[1.50,10.90],[5.60,10.90]], thickness=P),          # bedroom1/kitchen
    dict(path=[[7.60,11.00],[10.20,11.00]], thickness=P),         # bath top
    dict(path=[[10.20,8.28],[10.20,11.00]], thickness=P),         # bath / lobby east
    dict(path=[[12.00,11.00],[12.00,14.40]], thickness=P),        # dining / bedroom2
    dict(path=[[7.60,11.00],[16.30,11.00]], thickness=P),         # dining / lobby split
    # --- unit 2 ---
    dict(path=[[16.30,8.40],[17.80,8.40]], thickness=P),          # hall / living
    dict(path=[[17.80,8.40],[19.60,8.40]], thickness=0),          # kitchen / living (open)
    dict(path=[[19.60,8.40],[23.50,8.40]], thickness=P),          # bath+store / living
    dict(path=[[19.60,0.00],[19.60,8.40]], thickness=P),          # bed1 / bed2
    dict(path=[[16.30,5.20],[23.50,5.20]], thickness=P),          # bedrooms / hall+bath
    dict(path=[[17.80,5.20],[17.80,8.40]], thickness=0),          # hall / kitchen (open)
    dict(path=[[19.60,5.20],[19.60,8.40]], thickness=P),          # kitchen / bath
    dict(path=[[21.40,5.20],[21.40,8.40]], thickness=P),          # bath / storeroom
    dict(path=[[16.30,12.00],[23.50,12.00]], thickness=0),        # living / dining open line
]

labels = [
    dict(at=[8.0,7.4], type='corridor'),
    # unit 0
    dict(at=[2.0,5.0], type='bedroom', unit=0),
    dict(at=[5.5,2.0], type='living', unit=0),
    dict(at=[9.5,1.6], type='kitchen', unit=0),
    dict(at=[8.3,5.0], type='corridor', unit=0),
    dict(at=[10.4,5.0], type='bathroom', unit=0),
    # unit 1
    dict(at=[3.0,12.5], type='bedroom', unit=1),
    dict(at=[3.0,9.5], type='kitchen', unit=1),
    dict(at=[6.6,11.0], type='corridor', unit=1),
    dict(at=[8.9,9.6], type='bathroom', unit=1),
    dict(at=[5.0,15.5], type='living', unit=1),
    dict(at=[5.0,17.9], type='balcony', unit=1),
    dict(at=[9.8,12.5], type='dining', unit=1),
    dict(at=[14.0,12.5], type='bedroom', unit=1),
    dict(at=[11.3,9.6], type='corridor'),
    # unit 2
    dict(at=[19.7,10.0], type='living', unit=2),
    dict(at=[19.7,12.8], type='dining', unit=2),
    dict(at=[17.8,2.8], type='bedroom', unit=2),
    dict(at=[21.0,2.8], type='bedroom', unit=2),
    dict(at=[17.0,6.8], type='corridor', unit=2),
    dict(at=[18.5,6.8], type='kitchen', unit=2),
    dict(at=[20.3,6.8], type='bathroom', unit=2),
    dict(at=[22.2,6.8], type='storeroom', unit=2),
]

doors = [
    # public corridor connections
    dict(at=[8.3,6.60], width=1.0, kind='entrance'),   # unit0
    dict(at=[6.6,8.28], width=1.0, kind='entrance'),   # unit1
    dict(at=[16.30,7.0], width=1.0, kind='entrance'),  # unit2
    dict(at=[13.6,6.60], width=0.9, kind='room'),      # staircase
    dict(at=[13.8,8.28], width=0.9, kind='room'),      # elevator
    dict(at=[11.3,8.28], width=0.9, kind='room'),      # lift lobby / common
    # unit 0
    dict(at=[7.40,5.0], width=0.8, kind='room'),   # hall <-> living
    dict(at=[8.3,3.00], width=0.8, kind='room'),   # hall <-> kitchen
    dict(at=[9.30,5.0], width=0.8, kind='room'),   # hall <-> bathroom
    dict(at=[4.90,5.0], width=0.8, kind='room'),   # bedroom <-> living
    dict(at=[7.40,2.0], width=0.8, kind='room'),   # kitchen <-> living
    # unit 1
    dict(at=[5.60,9.5], width=0.8, kind='room'),
    dict(at=[5.60,12.5], width=0.8, kind='room'),
    dict(at=[7.60,9.6], width=0.8, kind='room'),
    dict(at=[6.6,14.02], width=0.8, kind='room'),
    dict(at=[7.60,12.5], width=0.8, kind='room'),
    dict(at=[12.00,12.5], width=0.8, kind='room'),
    dict(at=[5.0,16.50], width=0.8, kind='room'),
    # unit 2
    dict(at=[17.0,8.40], width=0.8, kind='room'),
    dict(at=[17.0,5.20], width=0.8, kind='room'),
    dict(at=[19.60,6.8], width=0.8, kind='room'),
    dict(at=[21.40,6.8], width=0.8, kind='room'),
    dict(at=[22.0,8.40], width=0.8, kind='room'),
    dict(at=[20.5,5.20], width=0.8, kind='room'),
    dict(at=[22.0,5.20], width=0.8, kind='room'),
]

if __name__ == '__main__':
    report(walls, labels)
