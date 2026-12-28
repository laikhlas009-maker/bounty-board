/**
 * bounty-shelf-life.js — Frontend UI Hook for Shelf Life & Stock Rotation Metrics
 */
(function() {
  'use strict';

  window.BountyShelfLifeWidget = {
    render: function(containerId, data) {
      const container = document.getElementById(containerId);
      if (!container) return;

      const { shelfLifeDays, currentStock, dailyDemand, turnoverRate } = data;
      const isAtRisk = currentStock < (dailyDemand * 3);

      container.innerHTML = `
        <div class="p-4 bg-white rounded-lg shadow-md border ${isAtRisk ? 'border-red-500 bg-red-50' : 'border-gray-200'}">
          <h3 class="text-lg font-semibold text-gray-800 flex items-center justify-between">
            <span>Stock & Shelf Life Diagnostics</span>
            <span class="text-xs px-2 py-1 rounded ${isAtRisk ? 'bg-red-200 text-red-800' : 'bg-green-200 text-green-800'}">
              ${isAtRisk ? 'Stock Critical' : 'Healthy'}
            </span>
          </h3>
          <div class="grid grid-cols-2 gap-4 mt-3">
            <div class="bg-gray-50 p-3 rounded">
              <span class="text-xs text-gray-500 uppercase font-bold">Shelf Life Remaining</span>
              <p class="text-xl font-bold text-gray-900">${shelfLifeDays} Days</p>
            </div>
            <div class="bg-gray-50 p-3 rounded">
              <span class="text-xs text-gray-500 uppercase font-bold">Daily Demand</span>
              <p class="text-xl font-bold text-gray-900">${dailyDemand} units/day</p>
            </div>
            <div class="bg-gray-50 p-3 rounded">
              <span class="text-xs text-gray-500 uppercase font-bold">Current Stock</span>
              <p class="text-xl font-bold text-gray-900">${currentStock} units</p>
            </div>
            <div class="bg-gray-50 p-3 rounded">
              <span class="text-xs text-gray-500 uppercase font-bold">Turnover Rate</span>
              <p class="text-xl font-bold text-gray-900">${turnoverRate}x</p>
            </div>
          </div>
        </div>
      `;
    }
  };
})();
