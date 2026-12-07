#include "../Source/Motherlode/Simulation/Universe.h"
#include <iostream>
#include <cassert>
using namespace Motherlode;
int main(){
 const auto a=GenerateSector({-100,23,9876}),b=GenerateSector({-100,23,9876});
 assert(a.size()==b.size());std::set<uint64_t> ids;
 for(int x=-10;x<=10;x++)for(int y=-10;y<=10;y++){
  for(const auto& s:GenerateSector({x,y,0})){
   assert(ids.insert(s.Id).second);assert(s.SectorPositionLY.X>=0&&s.SectorPositionLY.X<8);
   double previous=0;for(const auto& p:s.Planets){assert(p.Path.RadiusAU>previous);previous=p.Path.RadiusAU;
    auto start=OrbitPositionAU(p.Path,0),end=OrbitPositionAU(p.Path,p.Path.PeriodDays);
    assert(std::abs(start.X-end.X)<1e-9&&std::abs(start.Y-end.Y)<1e-9);
   }
  }
 }
 for(size_t i=0;i<a.size();i++){assert(a[i].Id==b[i].Id);assert(a[i].SectorPositionLY.X==b[i].SectorPositionLY.X);assert(a[i].Planets.size()==b[i].Planets.size());}
 Market market;Pilot pilot;const auto credits=market.Credits+pilot.Credits;const auto stock=market.Stock[0]+pilot.Cargo[0];
 assert(Trade(market,pilot,Commodity::Food,10,true)==TradeResult::Ok);
 assert(market.Credits+pilot.Credits==credits&&market.Stock[0]+pilot.Cargo[0]==stock);
 const auto cash=pilot.Credits;assert(Trade(market,pilot,Commodity::Food,100000,true)!=TradeResult::Ok);assert(pilot.Credits==cash);
 assert(Trade(market,pilot,Commodity::Food,-1,true)==TradeResult::Invalid);
 assert(Trade(market,pilot,Commodity::Food,10,false)==TradeResult::Ok);
 assert(market.Credits+pilot.Credits==credits&&market.Stock[0]+pilot.Cargo[0]==stock);
 pilot.Location=1;Delivery job{1,1,2,3,1200,5};int64_t budget=10000;
 assert(Accept(job,pilot,0,budget));assert(!Accept(job,pilot,0,budget));assert(budget==8800&&pilot.ReservedCargo==3);
 assert(!Resolve(job,pilot,1,budget));pilot.Location=2;assert(Resolve(job,pilot,1,budget));const auto paid=pilot.Credits;
 assert(!Resolve(job,pilot,1,budget)&&pilot.Credits==paid&&pilot.ReservedCargo==0);
 Delivery expired{2,2,3,4,500,3};assert(Accept(expired,pilot,1,budget));assert(Resolve(expired,pilot,4,budget));assert(expired.State==MissionState::Failed&&pilot.ReservedCargo==0&&budget==8800);
 Civilization c;c.ResearchQueue.push_back({"orbital-survey",100});c.ProductionQueue.push_back({"survey-probe",80});
 for(int d=0;d<10;d++)c.Tick();assert(c.Technologies.count("orbital-survey"));assert(c.CompletedProduction.size()==1&&c.Ore==120);
 for(int d=0;d<100;d++)c.Tick();assert(c.CompletedProduction.size()==1);
 Diplomacy relations;relations.Set(1,2,Relation::Trade);assert(relations.Get(2,1)==Relation::Trade);assert(relations.Get(3,4)==Relation::Neutral);
 std::cout<<ids.size()<<" unique generated systems; deterministic replay, orbital periodicity, trade conservation, atomic rejection, mission payout/expiry, research/production and diplomacy tests passed.\n";
}
